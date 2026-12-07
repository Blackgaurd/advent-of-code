use std::{
    collections::{HashMap, VecDeque},
    io::{self, Read},
};

fn parse_line(line: &str) -> (i64, Vec<i64>) {
    let (start, dests) = line.split_once("-").unwrap();
    (
        start.parse().unwrap(),
        dests.split(',').map(|x| x.parse().unwrap()).collect(),
    )
}

fn read_input() -> HashMap<i64, Vec<i64>> {
    let mut input = String::new();
    io::stdin().read_to_string(&mut input).unwrap();

    let mut adj: HashMap<i64, Vec<i64>> = HashMap::new();
    for line in input.lines() {
        let (start, dests) = parse_line(line);
        adj.entry(start).or_default().extend(dests.clone());
        for d in dests {
            adj.entry(d).or_default().push(start);
        }
    }
    adj
}

fn add_tuple(a: (i64, i64), b: (i64, i64)) -> (i64, i64) {
    (a.0 + b.0, a.1 + b.1)
}

fn sub_tuple(a: (i64, i64), b: (i64, i64)) -> (i64, i64) {
    (a.0 - b.0, a.1 - b.1)
}

fn derive_coord(
    num: i64,
    adj: &HashMap<i64, Vec<i64>>,
    coords: &HashMap<i64, (i64, i64)>,
) -> (i64, i64) {
    let mut neighbours_with_coord: Vec<_> = adj[&num]
        .iter()
        .filter(|&nxt| coords.contains_key(nxt))
        .collect();
    if neighbours_with_coord.len() == 1 {
        // this neighbour should only have one coordinated neighbour
        let neighbour = neighbours_with_coord.pop().unwrap();
        let mut second_neighbours: Vec<_> = adj[&neighbour]
            .iter()
            .filter(|&nxt| coords.contains_key(nxt))
            .collect();
        if second_neighbours.len() != 1 {
            panic!("something wrong {num} {neighbour} {second_neighbours:?}");
        }
        let second_neighbour = second_neighbours.pop().unwrap();

        let neighbour_coord = coords[&neighbour];
        let second_coord = coords[&second_neighbour];
        let delta = sub_tuple(neighbour_coord, second_coord);
        add_tuple(neighbour_coord, delta)
    } else if neighbours_with_coord.len() == 2 {
        let neighbour1 = neighbours_with_coord.pop().unwrap();
        let neighbour2 = neighbours_with_coord.pop().unwrap();
        let shared_neighbour = adj[&neighbour1]
            .iter()
            .filter(|&nxt| coords.contains_key(nxt) && adj[&neighbour2].contains(nxt))
            .next()
            .unwrap();

        let neighbour1_coord = coords[&neighbour1];
        let neighbour2_coord = coords[&neighbour2];
        let shared_neighbour_coord = coords[&shared_neighbour];

        let delta1 = sub_tuple(neighbour1_coord, shared_neighbour_coord);
        add_tuple(neighbour2_coord, delta1)
    } else {
        panic!("this shouldn't happen");
    }
}

fn generate_grid_coords(adj: &HashMap<i64, Vec<i64>>) -> HashMap<i64, (i64, i64)> {
    // the way that bfs works on a grid, if we pin the first few coords,
    // every node we visit afterwards will have two already visited neighbours,
    // and we can derive its coordinate from its visisted neighbours
    // arbitrarily start from a node with deg = 2 (a corner)
    const D2: [(i64, i64); 2] = [(0, 1), (1, 0)];

    let mut coords = HashMap::new();
    let mut q = VecDeque::new();
    let (&start, _) = adj.iter().find(|(_, v)| v.len() == 2).unwrap();
    println!("{start}");
    coords.insert(start, (0, 0));
    for (nxt, d) in adj[&start].iter().zip(D2) {
        coords.insert(*nxt, d);
        q.push_back(*nxt);
    }

    while !q.is_empty() {
        let mut new_coords = HashMap::new();
        while let Some(cur) = q.pop_front() {
            for &nxt in &adj[&cur] {
                if !coords.contains_key(&nxt) && !new_coords.contains_key(&nxt) {
                    new_coords.insert(nxt, derive_coord(nxt, adj, &coords));
                }
            }
        }

        q.extend(new_coords.keys());
        coords.extend(new_coords);
    }

    coords
}

const COORD1: (f64, f64) = (47f64, 30f64);
const COORD2: (f64, f64) = (29f64, 59f64);
const COORD3: (f64, f64) = (56f64, 35f64);

// my intuition is telling me this is a linear transformation
// its just scaling and rotating a triangle
// except im not good enough at linear algebra to do this in a smart way
fn to_f64(p: (i64, i64)) -> (f64, f64) {
    (p.0 as f64, p.1 as f64)
}

// returns (A, b) such that dst = A * src + b
fn affine_from_triangles(
    src: [(f64, f64); 3],
    dst: [(f64, f64); 3],
) -> ([[f64; 2]; 2], (f64, f64)) {
    // edges from corner 0, in both triangles
    let (ux, uy) = (src[1].0 - src[0].0, src[1].1 - src[0].1);
    let (vx, vy) = (src[2].0 - src[0].0, src[2].1 - src[0].1);
    let (ux2, uy2) = (dst[1].0 - dst[0].0, dst[1].1 - dst[0].1);
    let (vx2, vy2) = (dst[2].0 - dst[0].0, dst[2].1 - dst[0].1);

    // invert the 2x2 matrix of source edges
    let det = ux * vy - vx * uy;
    let (i00, i01) = (vy / det, -vx / det);
    let (i10, i11) = (-uy / det, ux / det);

    // A = (dst edges) * (inverse of src edges)
    let a = [
        [ux2 * i00 + vx2 * i10, ux2 * i01 + vx2 * i11],
        [uy2 * i00 + vy2 * i10, uy2 * i01 + vy2 * i11],
    ];

    // shift so corner 0 lands in the right place
    let b = (
        dst[0].0 - (a[0][0] * src[0].0 + a[0][1] * src[0].1),
        dst[0].1 - (a[1][0] * src[0].0 + a[1][1] * src[0].1),
    );
    (a, b)
}

fn apply(a: [[f64; 2]; 2], b: (f64, f64), p: (f64, f64)) -> (f64, f64) {
    (
        a[0][0] * p.0 + a[0][1] * p.1 + b.0,
        a[1][0] * p.0 + a[1][1] * p.1 + b.1,
    )
}

fn transform_coord(coords: &HashMap<i64, (i64, i64)>, num: i64) -> (f64, f64) {
    let src = [to_f64(coords[&1]), to_f64(coords[&2]), to_f64(coords[&3])];
    let dst = [COORD1, COORD2, COORD3];
    let (a, b) = affine_from_triangles(src, dst);
    apply(a, b, to_f64(coords[&num]))
}

fn main() {
    const TARGET: i64 = 2026;
    let adj = read_input();
    let coords = generate_grid_coords(&adj);
    let target_coord = transform_coord(&coords, TARGET);
    println!("{target_coord:?}");
}

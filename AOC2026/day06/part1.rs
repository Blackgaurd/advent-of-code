use std::{
    collections::{HashMap, VecDeque},
    io::{self, Read},
};

fn parse_line(line: &str) -> (u64, Vec<u64>) {
    let (start, dests) = line.split_once("-").unwrap();
    (
        start.parse().unwrap(),
        dests.split(',').map(|x| x.parse().unwrap()).collect(),
    )
}

fn read_input() -> HashMap<u64, Vec<u64>> {
    let mut input = String::new();
    io::stdin().read_to_string(&mut input).unwrap();

    let mut adj: HashMap<u64, Vec<u64>> = HashMap::new();
    for line in input.lines() {
        let (start, dests) = parse_line(line);
        adj.entry(start).or_default().extend(dests.clone());
        for d in dests {
            adj.entry(d).or_default().push(start);
        }
    }
    adj
}

fn bfs_max_dist(start: u64, adj: &HashMap<u64, Vec<u64>>) -> u64 {
    let mut dis: HashMap<u64, u64> = HashMap::new();
    dis.insert(start, 0);
    let mut q = VecDeque::new();
    q.push_back(start);

    while let Some(cur) = q.pop_front() {
        for &nxt in &adj[&cur] {
            if dis[&cur] + 1 < *dis.get(&nxt).unwrap_or(&u64::MAX) {
                dis.insert(nxt, dis[&cur] + 1);
                q.push_back(nxt);
            }
        }
    }
    *dis.values().max().unwrap()
}

fn get_center(adj: &HashMap<u64, Vec<u64>>) -> u64 {
    *adj.keys().min_by_key(|k| bfs_max_dist(**k, adj)).unwrap()
}

fn main() {
    let adj = read_input();
    let ans = get_center(&adj);
    println!("{ans}");
}

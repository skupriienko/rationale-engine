#![forbid(unsafe_code)]

use std::env;
use std::fs;
use std::io::{self, Read};
use std::process;

fn main() {
    let input = match env::args().nth(1) {
        Some(path) => match fs::read_to_string(&path) {
            Ok(content) => content,
            Err(err) => {
                eprintln!("rationale-rs: failed to read '{}': {}", path, err);
                process::exit(1);
            }
        },
        None => {
            let mut buf = String::new();
            if let Err(err) = io::stdin().read_to_string(&mut buf) {
                eprintln!("rationale-rs: failed to read stdin: {}", err);
                process::exit(1);
            }
            buf
        }
    };

    println!("{}", rationale_rs::scan_rationale_str(&input));
}

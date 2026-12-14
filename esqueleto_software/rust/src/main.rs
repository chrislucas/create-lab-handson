//! Comando lab: lista e roda os experimentos do laboratório.
use std::process::ExitCode;

fn main() -> ExitCode {
    let args: Vec<String> = std::env::args().skip(1).collect();
    let code = labkit::lab::run_cli(
        &args,
        &mut std::io::stdout(),
        &mut std::io::stderr(),
        &labkit::experiments::registry(),
    );
    ExitCode::from(code)
}

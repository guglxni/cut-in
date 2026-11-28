// Copy into evals/examples/ of the Nasiko revision in the accompanying README.
use nasiko_evals::{diff, gate, grade, spec, testlog};
use std::{collections::BTreeMap, env, error::Error, fs, path::Path, process::Command};

const BASE: &str = "4101991898ee7a09fe1706daca24af5e1e054862";
const FIX: &str = "d5dcc74d0255d3dbcbb9f0bba208bdde2e40ec54";

fn git(repo: &Path, args: &[&str]) -> Result<String, Box<dyn Error>> {
    let output = Command::new("git")
        .arg("-C")
        .arg(repo)
        .args(args)
        .output()?;
    if !output.status.success() {
        return Err(format!("git {} failed", args.join(" ")).into());
    }
    Ok(String::from_utf8(output.stdout)?)
}

fn main() -> Result<(), Box<dyn Error>> {
    let args: Vec<_> = env::args_os().skip(1).collect();
    if args.len() != 2 {
        return Err("expected paths to the Rich checkout and its observations".into());
    }
    let repo = Path::new(&args[0]);
    let logs = Path::new(&args[1]);
    let tree = git(repo, &["ls-tree", "-rt", BASE])?;
    let mut root = Vec::new();
    for entry in tree.lines() {
        let (meta, path) = entry.split_once('\t').ok_or("invalid tree entry")?;
        if spec::python_layout_entry(path, meta.split_whitespace().next().ok_or("missing mode")?) {
            root.push(path.to_owned());
        }
    }
    let mut files = BTreeMap::new();
    for name in spec::DETECT_FILES {
        if root.iter().any(|entry| entry == name) {
            files.insert(
                name.to_owned(),
                git(repo, &["show", &format!("{BASE}:{name}")])?,
            );
        }
    }
    let env = spec::propose("Textualize/rich", &root, &files)?;
    let changed = diff::parse_unified(&git(repo, &["diff", BASE, FIX])?)?;
    if env.protected_change(&changed).is_some() {
        return Err("protected runner file changed".into());
    }
    let split = diff::split_tests(changed, &env.test_rules());
    if !split.mixed.is_empty() {
        return Err("mixed production and test edits".into());
    }
    let scope = spec::python_test_scope(&split.test).ok_or("no valid test scope")?;
    println!("image={} scope={}", env.toolchain_image, scope.join(","));
    let mut runs = Vec::new();
    let mut exits = Vec::new();
    for name in ["pristine", "before-1", "before-2", "after-1", "after-2"] {
        let log = fs::read_to_string(logs.join(format!("{name}.txt")))?;
        let header = log.lines().next().ok_or("missing exit codes")?;
        let exit = header
            .strip_prefix("# collection_exit=0 pytest_exit=")
            .ok_or("collection failed")?
            .parse::<i32>()?;
        if !(0..=1).contains(&exit) {
            return Err("pytest could not run this suite".into());
        }
        let results = testlog::parse_for_grading(env.log_parser, &log)?;
        println!("{name}: {} parsed, pytest exit {exit}", results.len());
        runs.push(gate::RunOutcome {
            built: true,
            results,
        });
        exits.push(exit);
    }
    let verdict = gate::judge(&gate::GateRuns {
        pristine: runs[0].clone(),
        before: runs[1..3].to_vec(),
        after: runs[3..5].to_vec(),
    });
    let gate::GateVerdict::Reproducible(lists) = verdict else {
        return Err(format!("native qualification: {verdict:?}").into());
    };
    println!(
        "reproducible: FAIL_TO_PASS={:?} PASS_TO_PASS={} flaky={}",
        lists.fail_to_pass,
        lists.pass_to_pass.len(),
        lists.flaky.len()
    );
    for (name, index, empty) in [("base", 1, true), ("upstream fix", 3, false)] {
        let result = grade::grade(&grade::GradeInput {
            fail_to_pass: &lists.fail_to_pass,
            pass_to_pass: &lists.pass_to_pass,
            agent_exit: grade::AgentExit::Finished,
            patch_is_empty: empty,
            script_exit: Some(exits[index]),
            results: &runs[index].results,
        });
        println!(
            "{name}: resolved={} fail-to-pass={}/{} pass-to-pass={}/{}",
            result.resolved,
            result.f2p_passed,
            result.f2p_total,
            result.p2p_passed,
            result.p2p_total
        );
    }
    Ok(())
}

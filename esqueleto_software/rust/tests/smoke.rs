//! Testes de fumaça dos instrumentos e da CLI, pela API pública (como o código do lab vai usá-los).
use labkit::experiments::registry;
use labkit::instrument::{BenchOptions, Counters, Rng, Tracer, for_all, measure};
use labkit::lab::{exit, run_cli};

/// Vetores do SplitMix64: os mesmos nos testes dos esqueletos Go, Java e Kotlin.
#[test]
fn rng_matches_splitmix64_vectors() {
    let mut r = Rng::new(0);
    assert_eq!(r.next_u64(), 0xE220_A839_7B1D_CDAF);
    assert_eq!(r.next_u64(), 0x6E78_9E6A_A1B9_65F4);
    assert_eq!(r.next_u64(), 0x06C4_5D18_8009_454F);
    let mut r7 = Rng::new(7);
    let draws: Vec<usize> = (0..5).map(|_| r7.next_below(100)).collect();
    assert_eq!(draws, [87, 4, 46, 3, 74]);
    let mut a: Vec<u32> = (0..10).collect();
    Rng::new(42).shuffle(&mut a);
    assert_eq!(a, [0, 9, 5, 8, 6, 4, 7, 2, 1, 3]);
}

#[test]
fn counters_count_and_off_is_no_op() {
    let mut c = Counters::new(true);
    c.inc("b");
    c.add("a", 41);
    c.inc("a");
    assert_eq!(c.get("a"), 42);
    assert_eq!(c.names(), ["a", "b"]);
    assert!(c.to_string().contains("a 42"), "{c}");
    c.reset();
    assert_eq!(c.get("a"), 0);
    let mut off = Counters::off();
    off.inc("x");
    assert_eq!(off.get("x"), 0);
}

#[test]
fn tracer_indents_limits_and_is_lazy_when_off() {
    let mut t = Tracer::new(true, 2);
    t.event(0, || "raiz".into());
    t.event(2, || "folha 1".into());
    t.event(1, || "descartado".into());
    assert_eq!(t.events(), ["raiz", "    folha 1"]);
    assert_eq!(t.dropped(), 1);
    Tracer::off().event(0, || panic!("montou a mensagem com o tracer desligado"));
}

#[test]
fn bench_orders_stats() {
    let mut calls = 0;
    let s = measure("soma", BenchOptions { warmup: 2, runs: 5 }, || {
        calls += 1;
        calls
    });
    assert_eq!(calls, 7);
    assert_eq!(s.runs, 5);
    assert!(s.min <= s.median && s.median <= s.max, "{s}");
}

#[test]
fn for_all_reports_seed_and_case() {
    for_all(
        1,
        200,
        |r| r.next_below(10),
        |n| if *n < 10 { Ok(()) } else { Err("fora".into()) },
    );
    let failure = std::panic::catch_unwind(|| {
        for_all(
            3,
            200,
            |r| r.next_below(10),
            |n| if *n == 9 { Err("achei 9".into()) } else { Ok(()) },
        );
    })
    .expect_err("deveria falhar");
    let msg = failure.downcast_ref::<String>().expect("mensagem");
    assert!(msg.contains("seed=3") && msg.contains("caso: 9"), "{msg}");
}

#[test]
fn ready_experiments_run_and_placeholders_point_to_their_step() {
    let reg = registry();
    for e in reg.all() {
        let (mut out, mut err) = (Vec::new(), Vec::new());
        let code = run_cli(&[e.name.to_string(), "--trace".into()], &mut out, &mut err, &reg);
        let want = if e.step > 0 { exit::PENDING } else { exit::OK };
        assert_eq!(code, want, "{}:\n{}", e.name, String::from_utf8_lossy(&out));
    }
    let mut out = Vec::new();
    run_cli(
        &["instrumentos".into(), "--seed".into(), "42".into()],
        &mut out,
        &mut Vec::new(),
        &reg,
    );
    let out = String::from_utf8(out).unwrap();
    assert!(
        out.contains("saída:   [0, 1, 2, 3, 4, 5, 6, 7]") && out.contains("comparisons"),
        "{out}"
    );
}

import csv
import io
import time
from flask import Flask, Response, jsonify, render_template, request

app = Flask(__name__)


def hanoi_recursive(n: int, src: str, dst: str, aux: str, depth: int = 0) -> tuple[int, int]:
    if n == 0:
        return 0, depth
    moves1, max_d1 = hanoi_recursive(n - 1, src, aux, dst, depth + 1)
    moves2, max_d2 = hanoi_recursive(n - 1, aux, dst, src, depth + 1)
    return moves1 + 1 + moves2, max(depth, max_d1, max_d2)


def hanoi_iterative(n: int) -> tuple[int, int]:
    total_moves = (1 << n) - 1
    # Simulasi stack eksplisit berbasis frame (n, src, dst, aux)
    stack = [(n, "A", "C", "B")]
    max_stack = len(stack)
    moves = 0

    while stack:
        curr_n, src, dst, aux = stack.pop()
        if curr_n == 1:
            moves += 1
        else:
            stack.append((curr_n - 1, aux, dst, src))
            stack.append((1, src, dst, aux))
            stack.append((curr_n - 1, src, aux, dst))
            if len(stack) > max_stack:
                max_stack = len(stack)

    return moves, max_stack


def run_benchmark(n_start: int, n_end: int, runs: int) -> list[dict]:
    results = []
    for n in range(n_start, n_end + 1):
        rec_total = 0.0
        iter_total = 0.0
        expected_moves = (1 << n) - 1
        rec_moves = expected_moves
        iter_moves = expected_moves
        rec_max_depth = n
        iter_max_stack = 0

        for _ in range(runs):
            t0 = time.perf_counter()
            rec_moves, rec_max_depth = hanoi_recursive(n, "A", "C", "B")
            t1 = time.perf_counter()
            rec_total += (t1 - t0) * 1000.0

            t2 = time.perf_counter()
            iter_moves, iter_max_stack = hanoi_iterative(n)
            t3 = time.perf_counter()
            iter_total += (t3 - t2) * 1000.0

        rec_avg = rec_total / runs
        iter_avg = iter_total / runs

        if rec_avg < iter_avg:
            faster = "Rekursif"
        elif iter_avg < rec_avg:
            faster = "Iteratif"
        else:
            faster = "Sama"

        results.append(
            {
                "n": n,
                "steps": expected_moves,
                "rec_moves": rec_moves,
                "iter_moves": iter_moves,
                "rec_ms": round(rec_avg, 4),
                "iter_ms": round(iter_avg, 4),
                "rec_depth": rec_max_depth,
                "iter_stack": iter_max_stack,
                "faster": faster,
            }
        )
    return results


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/api/benchmark", methods=["POST"])
def api_benchmark():
    data = request.get_json(silent=True) or {}
    n_start = max(1, min(22, int(data.get("n_start", 1))))
    n_end = max(n_start, min(22, int(data.get("n_end", 16))))
    runs = max(1, min(15, int(data.get("runs", 3))))

    rows = run_benchmark(n_start, n_end, runs)
    return jsonify({"rows": rows})


@app.route("/api/export.csv", methods=["POST"])
def export_csv():
    data = request.get_json(silent=True) or {}
    rows = data.get("rows", [])

    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow(
        [
            "n",
            "langkah_2n_minus_1",
            "rekursif_ms",
            "iteratif_ms",
            "kedalaman_rekursif",
            "stack_iteratif",
            "lebih_cepat",
        ]
    )
    for r in rows:
        writer.writerow(
            [
                r.get("n"),
                r.get("steps"),
                r.get("rec_ms"),
                r.get("iter_ms"),
                r.get("rec_depth"),
                r.get("iter_stack"),
                r.get("faster"),
            ]
        )

    return Response(
        output.getvalue(),
        mimetype="text/csv",
        headers={"Content-Disposition": "attachment; filename=hasil_benchmark_hanoi.csv"},
    )


if __name__ == "__main__":
    app.run(debug=True)

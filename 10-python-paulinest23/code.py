import argparse
import os
import sys
from multiprocessing import Pool


def parse_log_file(filepath):
    if not filepath.endswith(".log"):
        return None

    name = os.path.basename(filepath)[:-4]

    status = "UNKNOWN"
    total_time = 0.0
    search_time = 0.0
    search_percent = 0.0
    simplify_time = 0.0
    simplify_percent = 0.0

    with open(filepath, "r") as f:
        for line in f:
            line = line.strip()

            if line.startswith("s "):
                status = line[2:].strip()

            elif "total real time since initialization:" in line:
                total_time = float(line.split(":")[1].split()[0])

            elif line.endswith("search"):
                parts = line.split()
                search_time = float(parts[1])
                search_percent = float(parts[2].replace("%", ""))

            elif line.endswith("simplify"):
                parts = line.split()
                simplify_time = float(parts[1])
                simplify_percent = float(parts[2].replace("%", ""))

    return (
        name,
        status,
        total_time,
        search_time,
        search_percent,
        simplify_time,
        simplify_percent,
    )


def print_stats(stats):
    print(
        f"{stats[0]},"
        f"{stats[1]},"
        f"{stats[2]},"
        f"{stats[3]},"
        f"{stats[4]},"
        f"{stats[5]},"
        f"{stats[6]}"
    )


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--file")
    parser.add_argument("--folder")
    parser.add_argument("--processes", type=int, default=1)
    parser.add_argument("--statistics", action="store_true")
    args = parser.parse_args()

    # Exercise 1
    if args.file:
        result = parse_log_file(args.file)
        if result is None:
            print("Error: file must end with .log", file=sys.stderr)
            sys.exit(1)
        print_stats(result)
        return

    # Exercise 2
    if not args.folder:
        print("Error: either --file or --folder must be given", file=sys.stderr)
        sys.exit(1)

    log_files = [
        os.path.join(args.folder, f)
        for f in os.listdir(args.folder)
        if f.endswith(".log")
    ]

    with Pool(processes=args.processes) as pool:
        results = pool.map(parse_log_file, log_files)

    summary = {
        "SATISFIABLE": 0,
        "UNSATISFIABLE": 0,
        "UNKNOWN": 0,
    }

    for r in results:
        if r is None:
            continue
        summary[r[1]] += 1
        if args.statistics:
            print_stats(r)

    total = sum(summary.values())
    print(
        f"total: {total}, "
        f"SATISFIABLE: {summary['SATISFIABLE']}, "
        f"UNSATISFIABLE: {summary['UNSATISFIABLE']}, "
        f"UNKNOWN: {summary['UNKNOWN']}"
    )


if __name__ == "__main__":
    main()

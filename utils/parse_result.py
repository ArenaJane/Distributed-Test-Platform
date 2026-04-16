def parse_result(output):
    total = 0
    passed = 0
    failed = 0

    for line in output.splitlines():
        if 'passed' in line:
            parts = line.split()
            for p in parts:
                if p.isdigit():
                    passed = int(p)
                    total = passed
        if 'failed' in line:
            parts = line.split()
            for p in parts:
                if p.isdigit():
                    failed = int(p)
                    total = passed+failed

    return {
        'total': total,
        'passed': passed,
        'failed': failed,
        'pass_rate': passed / total if total > 0 else 0.0
    }
"""사용법: python3 register.py <예측자 ID> <목표 ID> <봉인 파일>
봉인 파일은 이 저장소 밖에 보관하세요. 해시만 기록합니다."""
import csv, hashlib, sys
from datetime import datetime, timedelta, timezone
from pathlib import Path


def rows(p):
    with open(p, encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def add(p, row):
    with open(p, "a", encoding="utf-8", newline="") as f:
        csv.writer(f, lineterminator="\n").writerow(row)


def register(root, who, target, seal, now):
    sha = hashlib.sha256(Path(seal).read_bytes()).hexdigest()
    due = {r["target_id"]: r["deadline_kst"] for r in rows(root / "SCHEDULE.csv")}
    if target not in due:
        reason = "UNKNOWN_TARGET"
    elif now >= datetime.fromisoformat(due[target]):
        reason = "AFTER_DEADLINE"
    elif any((r["predictor_id"], r["target_id"]) == (who, target) for r in rows(root / "REGISTRY.csv")):
        reason = "DUPLICATE"
    else:
        add(root / "REGISTRY.csv", [who, target, sha, now.isoformat(timespec="seconds")])
        return True, f"{who},{target},{sha}"
    add(root / "ATTEMPTS.csv", [who, target, sha, now.isoformat(timespec="seconds"), reason])
    return False, reason


if __name__ == "__main__":
    if len(sys.argv) != 4:
        sys.exit(__doc__)
    ok, msg = register(Path(__file__).resolve().parent, *sys.argv[1:], datetime.now(timezone(timedelta(hours=9))))
    print("등록:" if ok else "거부:", msg)
    sys.exit(0 if ok else 1)

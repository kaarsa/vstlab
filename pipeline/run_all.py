"""
Master runner — executes all jobs in sequence or individually.
Usage:
  python run_all.py              # run job2 + deals + job3 (nightly)
  python run_all.py job1        # keyword harvest
  python run_all.py job5        # dashboard only
  python run_all.py all         # full pipeline
"""
import sys
from utils import log, telegram


def nightly():
    from job2_content_generator import run as job2
    from job_deals_updater import run as deals
    from job3_site_builder import run as job3
    log("runner", "Starting nightly run")
    shipped = job2()
    deals()
    job3()
    log("runner", f"Nightly run complete. {shipped} articles shipped.")


def weekly_harvest():
    from job1_keyword_harvester import run as job1
    from job4_link_checker import run as job4
    job1()
    job4()


def full():
    weekly_harvest()
    nightly()
    from job5_dashboard import run as job5
    job5()


if __name__ == "__main__":
    arg = sys.argv[1] if len(sys.argv) > 1 else "nightly"
    dispatch = {
        "nightly": nightly,
        "job1": lambda: __import__("job1_keyword_harvester").run(),
        "job2": lambda: __import__("job2_content_generator").run(),
        "job3": lambda: __import__("job3_site_builder").run(),
        "job4": lambda: __import__("job4_link_checker").run(),
        "job5": lambda: __import__("job5_dashboard").run(),
        "job6": lambda: __import__("job6_content_refresh").run(),
        "deals": lambda: __import__("job_deals_updater").run(),
        "all": full,
    }
    fn = dispatch.get(arg)
    if fn:
        fn()
    else:
        print(f"Unknown job: {arg}. Options: {list(dispatch.keys())}")

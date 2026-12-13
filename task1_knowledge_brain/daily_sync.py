
import time
import schedule

from app.crawler import crawl_articles


def run_daily_sync():
    print("\nStarting daily Knowledge Brain synchronization...")

    try:
        result = crawl_articles(limit=50, delay=0.5)

        print("Daily synchronization completed!")
        print("Results:", result)

    except Exception as error:
        print("Daily synchronization failed:", error)


# Run synchronization every day at 2:00 AM.
schedule.every().day.at("02:00").do(run_daily_sync)

print("Knowledge Brain daily sync scheduler started.")
print("Next scheduled time: 2:00 AM every day.")

while True:
    schedule.run_pending()
    time.sleep(60)

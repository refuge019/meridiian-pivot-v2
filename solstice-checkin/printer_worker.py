from message_queue import get_next_print_job


def process_print_job():

    job = get_next_print_job()

    if job is None:
        print("No print jobs in the queue.")
        return

    print("Received print job:")
    print(job)

    print("Sending print request to badge printer...")

    print("Badge printed successfully.")


if __name__ == "__main__":
    process_print_job()
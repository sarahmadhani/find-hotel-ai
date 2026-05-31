from app.modules.research.services import (
    generate_queries,
    search_internet,
    synthesize_answer,
)
from app.worker import celery_app


@celery_app.task
def start_process_hotel_search(destination: str):
    print("Generating queries....")
    queries = generate_queries(destination)

    full_results_content = ""

    for query in queries:
        print("Searching in internet", query)
        result = search_internet(query)
        if result is not None:
            full_results_content += result

    print("Synthesizing answer...")
    raw_report = synthesize_answer(destination, full_results_content)
    if raw_report is None:
        raise ValueError("Failed to synthesize answer")

    print("Saving report...")
    with open("hotel_report.md", "w") as file:
        file.write(raw_report)

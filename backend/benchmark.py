import time

from app.services.analysis_service import AnalysisService


TEST_CASES = [
    (
        "Website Development",
        "Build a modern website with a contact form. "
        "Complete it ASAP."
    ),
    (
        "E-commerce Application",
        "Develop an online clothing store with product search, "
        "shopping cart and Razorpay integration. "
        "Budget is INR 30,000."
    ),
    (
        "Power BI Dashboard",
        "Create a Power BI sales dashboard using our Excel "
        "sales data. It should show monthly revenue, "
        "profit and regional performance."
    ),
    (
        "Negative Requirements",
        "Build a portfolio website with Home, About and "
        "Contact pages. Do not include payment integration "
        "or user login."
    ),
    (
        "Detailed Client Request",
        "Build a responsive restaurant website with Home, "
        "Menu and Contact pages. Budget is INR 25,000. "
        "Deliver by 20 January 2027. The client will provide "
        "all menu content and images. The owner will approve "
        "the final website."
    ),
    (
        "Highly Vague Request",
        "I need something modern and user-friendly "
        "for my business. Make it fast and affordable."
    ),
    (
        "Conflicting Requirements",
        "Build a website with user login. "
        "The website must not include user login."
    ),
    (
        "Non-Software Project",
        "Create a promotional brochure for a college event. "
        "It should contain event details, registration "
        "information and sponsor logos. "
        "We need it by 10 January 2027."
    )
]


def main():

    completed = 0
    failed = 0
    response_times = []

    print("=" * 65)
    print("BRIEFREADY AI - FINAL REGRESSION BENCHMARK")
    print("Team ByteDetectives")
    print("=" * 65)

    for index, (name, request_text) in enumerate(
        TEST_CASES,
        start=1
    ):

        print(f"\nTEST {index}: {name}", flush=True)
        print("-" * 65)

        service = AnalysisService()
        start = time.perf_counter()

        try:

            result = service.analyze(request_text)

            elapsed = time.perf_counter() - start

            completed += 1
            response_times.append(elapsed)

            print("Execution: SUCCESS")
            print(f"Response time: {elapsed:.2f} seconds")
            print(f"AI attempts: {service.ai_service.attempt_count}")
            print(f"Summary: {result.summary.model_dump()}")

            print("\nREQUIREMENTS:")

            for requirement in result.requirements:

                print(
                    f"[{requirement.status}] "
                    f"{requirement.title} "
                    f"({requirement.category})"
                )

                if requirement.evidence:
                    print(
                        f"  Evidence: {requirement.evidence}"
                    )

            print("\nDELIVERABLES:")

            for item in result.deliverables_checklist:
                print(f"- {item}")

            print("\nCLIENT QUESTIONS:")

            for question in result.client_questions:
                print(
                    f"- [{question.priority}] "
                    f"{question.question}"
                )

            print("\nWARNINGS:")

            if result.warnings:

                for warning in result.warnings:
                    print(f"- {warning}")

            else:

                print("None")

        except Exception as error:

            failed += 1

            elapsed = time.perf_counter() - start

            print("Execution: FAILED")
            print(f"Elapsed time: {elapsed:.2f} seconds")
            print(f"Error: {error}")

        print("-" * 65, flush=True)

    print("\n" + "=" * 65)
    print("FINAL BENCHMARK SUMMARY")
    print("=" * 65)

    print(f"Total cases: {len(TEST_CASES)}")
    print(f"Successful executions: {completed}")
    print(f"Failed executions: {failed}")

    if response_times:

        print(
            "Average successful response time: "
            f"{sum(response_times) / len(response_times):.2f}s"
        )

        print(
            f"Fastest response: {min(response_times):.2f}s"
        )

        print(
            f"Slowest response: {max(response_times):.2f}s"
        )

    print(
        "\nSuccessful execution does not guarantee "
        "requirement extraction accuracy."
    )

    print("Review the extracted findings manually.")
    print("=" * 65)


if __name__ == "__main__":
    main()
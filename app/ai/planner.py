from dataclasses import dataclass


@dataclass
class Task:

    source: str

    table: str

    action: str


class QueryPlanner:

    """
    Creates execution plans.
    """

    def plan(self, question):

        q = question.lower()

        tasks = []

        if "product" in q:

            tasks.append(

                Task(

                    source="sql",

                    table="products",

                    action="search"

                )

            )

        if "service" in q:

            tasks.append(

                Task(

                    source="sql",

                    table="services",

                    action="search"

                )

            )

        if "feature" in q:

            tasks.append(

                Task(

                    source="sql",

                    table="product_features",

                    action="search"

                )

            )

        if "technology" in q:

            tasks.append(

                Task(

                    source="vector",

                    table="knowledge",

                    action="semantic"

                )

            )

        if not tasks:

            tasks.append(

                Task(

                    source="vector",

                    table="knowledge",

                    action="semantic"

                )

            )

        return tasks


query_planner = QueryPlanner()
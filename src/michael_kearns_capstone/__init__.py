"""CAP 931 classroom starter."""


def main():
    """Run an offline example without making an API request."""
    from .models import example_inputs
    from .workflow import run_sales_workflow

    print(run_sales_workflow(example_inputs(), mode="demo").report)

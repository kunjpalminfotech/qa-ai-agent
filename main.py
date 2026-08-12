import argparse
import sys

# Ensure stdout uses utf-8 to prevent UnicodeEncodeError on Windows
if sys.stdout.encoding != 'utf-8':
    sys.stdout.reconfigure(encoding='utf-8')

from clickup_generator import generate_clickup_ticket, ticket_to_markdown, ticket_to_clickup_json
from testcase_writer import simple_testcases_from_criteria, write_testcases_csv
from usecase_writer import generate_use_case
from reviewer_agent import review_with_llm
from qa_ai_workflow import qa_workflow


def cmd_gen_ticket(args):
    ticket = generate_clickup_ticket(
        args.title,
        args.desc,
        args.priority,
        args.assignee,
        args.tags and args.tags.split(','),
        args.due,
    )
    print(ticket_to_clickup_json(ticket))
    print("\nMarkdown preview:\n")
    print(ticket_to_markdown(ticket))


def cmd_gen_testcases(args):
    cases = simple_testcases_from_criteria(args.story, args.criteria)
    out = args.out or "testcases.csv"
    write_testcases_csv(cases, out)
    print(f"Wrote {len(cases)} test cases to {out}")


def cmd_gen_usecase(args):
    uc = generate_use_case(
        args.title,
        args.actor,
        args.description or "",
        args.pre or "",
        args.post or "",
        args.basic.split('|') if args.basic else None,
        args.alt.split('|') if args.alt else None,
    )
    print(uc)


def cmd_review_story(args):
    result = review_with_llm(args.title, args.desc or "", args.criteria or "")
    print("Review result:\n")
    print(result)


def cmd_qa_pipeline(args):
    result = qa_workflow(args.title, args.desc or "", args.criteria or "")
    print("\n=== Gap Analysis ===\n")
    print(result["review"])
    print("\n=== Use Case ===\n")
    print(result["use_case"])
    print("\n=== Test Cases ===\n")
    for tc in result["test_cases"]:
        print(f"{tc['TC ID']} | {tc['Test Case Title']} | {tc['Expected Result']}")


def main():
    p = argparse.ArgumentParser(description="QA AI Agent CLI")
    sub = p.add_subparsers(dest='cmd')

    g1 = sub.add_parser('gen_ticket')
    g1.add_argument('--title', required=True)
    g1.add_argument('--desc', required=True)
    g1.add_argument('--priority', default='normal')
    g1.add_argument('--assignee', default=None)
    g1.add_argument('--tags', default=None)
    g1.add_argument('--due', default=None)
    g1.set_defaults(func=cmd_gen_ticket)

    g2 = sub.add_parser('gen_testcases')
    g2.add_argument('--story', required=True)
    g2.add_argument('--criteria', required=True)
    g2.add_argument('--out', default=None)
    g2.set_defaults(func=cmd_gen_testcases)

    g3 = sub.add_parser('gen_usecase')
    g3.add_argument('--title', required=True)
    g3.add_argument('--actor', required=True)
    g3.add_argument('--description', default=None)
    g3.add_argument('--pre', default=None)
    g3.add_argument('--post', default=None)
    g3.add_argument('--basic', default=None, help='Pipe-separated basic flow steps')
    g3.add_argument('--alt', default=None, help='Pipe-separated alternate flows')
    g3.set_defaults(func=cmd_gen_usecase)

    g4 = sub.add_parser('review_story')
    g4.add_argument('--title', required=True)
    g4.add_argument('--desc', default=None)
    g4.add_argument('--criteria', default=None)
    g4.set_defaults(func=cmd_review_story)

    g5 = sub.add_parser('qa_pipeline')
    g5.add_argument('--title', required=True)
    g5.add_argument('--desc', default=None)
    g5.add_argument('--criteria', default=None)
    g5.set_defaults(func=cmd_qa_pipeline)

    args = p.parse_args()
    if not hasattr(args, 'func'):
        p.print_help()
        return
    args.func(args)


if __name__ == '__main__':
    main()

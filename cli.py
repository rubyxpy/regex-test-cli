#!/usr/bin/env python3
import argparse
import re
import sys
from typing import List, Optional


class Colors:
    GREEN = '\033[92m'
    YELLOW = '\033[93m'
    RED = '\033[91m'
    BLUE = '\033[94m'
    RESET = '\033[0m'
    BOLD = '\033[1m'


def highlight_matches(text: str, matches: List[re.Match], color: str = Colors.GREEN) -> str:
    """Highlight all matches in the text."""
    if not matches:
        return text
    
    result = []
    last_end = 0
    
    for match in matches:
        result.append(text[last_end:match.start()])
        result.append(f"{color}{Colors.BOLD}{text[match.start():match.end()]}{Colors.RESET}")
        last_end = match.end()
    
    result.append(text[last_end:])
    return ''.join(result)


def test_regex(pattern: str, text: str, flags: int = 0, show_groups: bool = True) -> None:
    """Test a regex pattern against text and display results."""
    try:
        compiled = re.compile(pattern, flags)
    except re.error as e:
        print(f"{Colors.RED}Error: Invalid regex pattern: {e}{Colors.RESET}", file=sys.stderr)
        sys.exit(1)
    
    matches = list(compiled.finditer(text))
    
    if not matches:
        print(f"{Colors.YELLOW}No matches found.{Colors.RESET}")
        return
    
    print(f"{Colors.BLUE}Found {len(matches)} match(es):{Colors.RESET}\n")
    print(highlight_matches(text, matches))
    print()
    
    if show_groups:
        for i, match in enumerate(matches, 1):
            print(f"{Colors.BOLD}Match {i}:{Colors.RESET}")
            print(f"  Full match: '{match.group(0)}'")
            print(f"  Position: {match.start()}-{match.end()}")
            
            if match.groups():
                print(f"  Groups:")
                for j, group in enumerate(match.groups(), 1):
                    print(f"    {j}: '{group}'")
            
            if match.groupdict():
                print(f"  Named groups:")
                for name, value in match.groupdict().items():
                    print(f"    {name}: '{value}'")
            print()


def main():
    parser = argparse.ArgumentParser(
        description='Test regular expressions against input text',
        formatter_class=argparse.RawDescriptionHelpFormatter
    )
    parser.add_argument('pattern', help='Regular expression pattern')
    parser.add_argument('text', nargs='?', help='Text to match against (or use --file)')
    parser.add_argument('-f', '--file', help='Read text from file')
    parser.add_argument('-i', '--ignore-case', action='store_true', help='Case-insensitive matching')
    parser.add_argument('-m', '--multiline', action='store_true', help='Multiline mode')
    parser.add_argument('-s', '--dotall', action='store_true', help='Dot matches newline')
    parser.add_argument('-v', '--verbose', action='store_true', help='Verbose regex mode')
    parser.add_argument('--no-groups', action='store_true', help='Hide group information')
    
    args = parser.parse_args()
    
    # Get text input
    if args.file:
        try:
            with open(args.file, 'r') as f:
                text = f.read()
        except IOError as e:
            print(f"{Colors.RED}Error reading file: {e}{Colors.RESET}", file=sys.stderr)
            sys.exit(1)
    elif args.text:
        text = args.text
    elif not sys.stdin.isatty():
        text = sys.stdin.read()
    else:
        parser.error('Provide text as argument, via --file, or through stdin')
    
    # Build flags
    flags = 0
    if args.ignore_case:
        flags |= re.IGNORECASE
    if args.multiline:
        flags |= re.MULTILINE
    if args.dotall:
        flags |= re.DOTALL
    if args.verbose:
        flags |= re.VERBOSE
    
    test_regex(args.pattern, text, flags, not args.no_groups)


if __name__ == '__main__':
    main()
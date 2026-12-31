#!/usr/bin/env python3
"""Validate the published course offline. Run with python scripts/check_site.py."""
import json
import sys
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urlsplit

ROOT = Path(__file__).resolve().parents[1]


class Page(HTMLParser):
    def __init__(self):
        super().__init__()
        self.ids = set()
        self.links = []
        self.quizzes = []
        self.quiz_containers = []
        self.duplicate_ids = []
        self.active = None

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        line = self.getpos()[0]
        if attrs.get('id'):
            if attrs['id'] in self.ids:
                self.duplicate_ids.append((line, attrs['id']))
            self.ids.add(attrs['id'])
        if 'quiz' in attrs.get('class', '').split() and 'data-quiz' in attrs:
            self.quiz_containers.append((line, attrs['data-quiz']))
        for key in ('href', 'src'):
            if attrs.get(key) is not None:
                self.links.append((line, key, attrs[key]))
        if tag == 'script' and attrs.get('type', '').lower() == 'application/json':
            self.active = []
            self.quizzes.append((line, attrs.get('id'), self.active))

    def handle_data(self, data):
        if self.active is not None:
            self.active.append(data)

    def handle_endtag(self, tag):
        if tag == 'script':
            self.active = None


def reject_constant(value):
    raise ValueError(f'{value} is not valid JSON')


def quiz_errors(chunks):
    try:
        data = json.loads(''.join(chunks), parse_constant=reject_constant)
    except ValueError as exc:
        yield f'malformed JSON: {exc}'
        return
    questions = data.get('questions') if isinstance(data, dict) else None
    if not isinstance(questions, list) or not questions:
        yield 'expected a nonempty questions array'
        return
    for i, question in enumerate(questions, 1):
        if not isinstance(question, dict):
            yield f'question {i}: expected an object'
            continue
        options = question.get('options')
        answer = question.get('answer')
        feedback = question.get('feedback')
        if not isinstance(options, list) or not options or not all(isinstance(x, str) for x in options):
            yield f'question {i}: expected a nonempty array of option strings'
            continue
        if type(answer) is not int or not 0 <= answer < len(options):
            yield f'question {i}: answer {answer!r} must be an index from 0 to {len(options) - 1}'
        if not isinstance(feedback, list) or len(feedback) != len(options) or not all(isinstance(x, str) for x in feedback):
            yield f'question {i}: expected one feedback string per option index'


def main():
    errors = external = local = 0
    cache = {}

    def report(path, line, message):
        nonlocal errors
        errors += 1
        print(f'{path.relative_to(ROOT)}:{line}: {message}', file=sys.stderr)

    def parse(path):
        if path not in cache:
            page = Page()
            page.feed(path.read_text(encoding='utf-8-sig'))
            page.close()
            cache[path] = page
        return cache[path]

    index = ROOT / 'index.html'
    pages = [index] if index.is_file() else []
    if not pages:
        report(index, 1, 'missing published root page')
    for folder in ('lessons', 'reference'):
        pages.extend(sorted((ROOT / folder).rglob('*.html')))

    for path in pages:
        try:
            page = parse(path)
        except (OSError, UnicodeError) as exc:
            report(path, 1, f'cannot read page: {exc}')
            continue
        for line, name in page.duplicate_ids:
            report(path, line, f'duplicate ID {name!r}')
        quiz_names = {name for _, name, _ in page.quizzes}
        for line, name in page.quiz_containers:
            if name not in quiz_names:
                report(path, line, f'quiz container references missing JSON {name!r}')
        for line, name, chunks in page.quizzes:
            for problem in quiz_errors(chunks):
                report(path, line, f'quiz {name!r}: {problem}')
        for line, attr, value in page.links:
            label = f'{attr}={value!r}'
            try:
                url = urlsplit(value)
                if url.scheme or url.netloc:
                    external += 1
                    continue
                local += 1
                relative = unquote(url.path)
                if relative.startswith('/') or '\\' in relative:
                    raise ValueError('use a relative URL that works under the project prefix')
                # Resolve URL segments before touching the filesystem; never walk
                # above the project prefix, even if the URL later re-enters it.
                parts = list(path.parent.relative_to(ROOT).parts)
                for part in relative.split('/'):
                    if part == '..':
                        if not parts:
                            raise ValueError('URL escapes the project prefix')
                        parts.pop()
                    elif part and part != '.':
                        parts.append(part)
                target = ROOT.joinpath(*parts) if relative else path
                if relative.endswith('/') or target.is_dir():
                    target /= 'index.html'
                if not target.resolve().is_relative_to(ROOT):
                    raise ValueError('target resolves outside the project')
                if not target.is_file():
                    raise ValueError(f'missing target {target.relative_to(ROOT)}')
                published = target.relative_to(ROOT)
                if published != Path('index.html') and published.parts[0] not in ('assets', 'lessons', 'reference'):
                    raise ValueError(f'target {published} is not included in the Pages artifact')
                fragment = unquote(url.fragment)
                if fragment and target.suffix.lower() in ('.html', '.htm') and fragment not in parse(target).ids:
                    raise ValueError(f'no ID {fragment!r} in {target.relative_to(ROOT)}')
            except (OSError, ValueError, RuntimeError) as exc:
                report(path, line, f'{label}: {exc}')

    print(f'{len(pages)} pages, {local} local references, {external} external or non-local URLs skipped (no network), {errors} errors.')
    return int(errors > 0)


if __name__ == '__main__':
    sys.exit(main())

import ast
import io
import textwrap
import tokenize
import unittest

from duplicate_code_detection import remove_comments_and_docstrings


class TestRemoveCommentsAndDocstrings(unittest.TestCase):
    def _assert_cleaned(self, source: str, expected: str) -> str:
        cleaned = remove_comments_and_docstrings(textwrap.dedent(source))
        self.assertEqual(ast.dump(ast.parse(cleaned)), ast.dump(ast.parse(expected)))
        tokens = tokenize.generate_tokens(io.StringIO(cleaned).readline)
        self.assertEqual([t for t in tokens if t.type == tokenize.COMMENT], [])
        return cleaned

    def test_strips_comments_and_docstrings(self) -> None:
        source = '''\
            # top comment
            """Module docstring."""
            class Box:
                """Class docstring."""
                x = 1
            def outer():
                """Function docstring."""
                def inner():
                    """Nested docstring."""
                    return 1
                return inner()  # inline comment
            async def fetch():
                """Async docstring."""
                return 2
            '''
        expected = (
            "class Box:\n    x = 1\n"
            "def outer():\n    def inner():\n        return 1\n    return inner()\n"
            "async def fetch():\n    return 2\n"
        )
        cleaned = self._assert_cleaned(source, expected)
        self.assertNotIn("top comment", cleaned)
        self.assertNotIn("inline comment", cleaned)

    def test_preserves_hash_strings_and_non_leading_expressions(self) -> None:
        source = '''\
            """Drop module docstring."""
            LABEL = "keep # double"  # real comment
            "non-leading module expr"
            def run():
                """Drop function docstring."""
                val = 'keep # single'
                "non-leading fn expr"
                return "return # hash"
            '''
        expected = (
            'LABEL = "keep # double"\n"non-leading module expr"\n'
            'def run():\n    val = "keep # single"\n    "non-leading fn expr"\n    return "return # hash"\n'
        )
        cleaned = self._assert_cleaned(source, expected)
        self.assertNotIn("real comment", cleaned)


if __name__ == "__main__":
    unittest.main()

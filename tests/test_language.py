import unittest
from core.interpreter import Interpreter


class LanguageTests(unittest.TestCase):
    def run_code(self, code, inputs=None):
        output = []
        answers = iter(inputs or [])
        interpreter = Interpreter(
            input_fn=lambda prompt: next(answers),
            output_fn=lambda value: output.append(value),
        )
        success = interpreter.run(code)
        self.assertTrue(success)
        return output, interpreter

    def test_text_and_variables(self):
        output, _ = self.run_code('set x to 7\ntext x + 5')
        self.assertEqual(output, [12])

    def test_if_else(self):
        output, _ = self.run_code(
            'set age to 21\nif age is greater than 18:\n    text "yes"\nelse:\n    text "no"'
        )
        self.assertEqual(output, ["yes"])

    def test_repeat(self):
        output, _ = self.run_code('repeat 3 times:\n    text "go"')
        self.assertEqual(output, ["go", "go", "go"])

    def test_function(self):
        output, _ = self.run_code(
            'function double(n):\n    return n * 2\ntext double(6)'
        )
        self.assertEqual(output, [12])

    def test_ask(self):
        output, _ = self.run_code(
            'ask "Name?" and save as name\ntext name', ["Ada"]
        )
        self.assertEqual(output, ["Ada"])


    def test_module_import(self):
        output = []
        interpreter = Interpreter(output_fn=lambda value: output.append(value))
        interpreter.runtime.project_root = __import__("pathlib").Path(__file__).resolve().parents[1]
        self.assertTrue(interpreter.run('import math\ntext square(5)'))
        self.assertEqual(output, [25])

    def test_top_level_return_is_reported(self):
        output = []
        interpreter = Interpreter(output_fn=lambda value: output.append(value))
        self.assertFalse(interpreter.run('return 5'))
        self.assertIn("return can only be used", output[0])


if __name__ == "__main__":
    unittest.main()

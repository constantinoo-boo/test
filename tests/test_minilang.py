import unittest

from minilang import Interpreter, Lexer, Parser


class MiniLangTests(unittest.TestCase):
    def run_program(self, source: str) -> list[str]:
        output: list[str] = []
        tokens = Lexer(source).tokens()
        statements = Parser(tokens).parse().statements
        interpreter = Interpreter(stdout=output.append)
        interpreter.interpret(statements)
        return output

    def test_math_and_vars(self) -> None:
        output = self.run_program("let a = 3 + 2 * 4; print(a);")
        self.assertEqual(output, ["11"])

    def test_function_and_return(self) -> None:
        program = """
        fn add(x, y) { return x + y; }
        print(add(4, 5));
        """
        output = self.run_program(program)
        self.assertEqual(output, ["9"])

    def test_control_flow(self) -> None:
        program = """
        let total = 0;
        let i = 0;
        while (i < 4) {
            total = total + i;
            i = i + 1;
        }
        if (total == 6) { print("ok"); } else { print("nope"); }
        """
        output = self.run_program(program)
        self.assertEqual(output, ["ok"])


if __name__ == "__main__":
    unittest.main()

"""Build an AST from the ADL grammar using ANTLR visitor support."""

from __future__ import annotations

from antlr4 import CommonTokenStream, InputStream

from .ast import (
    CausedRule,
    CausesRule,
    DeterminesRule,
    ExecutableRule,
    InitiallyRule,
    FunctionCall,
    Identifier,
    IntegerAtom,
    NegatedAtom,
    OneofRule,
    Program,
    SetLiteral,
)
from .generated.grammar.ADLLexer import ADLLexer
from .generated.grammar.ADLParser import ADLParser
from .generated.grammar.ADLVisitor import ADLVisitor


class ASTBuilder(ADLVisitor):
    """Visitor that produces AST nodes for each ADL construct."""

    def visitProg(self, ctx):
        return Program(
            actions=self.visit(ctx.actions()),
            fluents=self.visit(ctx.fluents()),
            rules=self.visit(ctx.rules()),
            initial_state=self.visit(ctx.initially()),
            goal_state=self.visit(ctx.goal()),
        )

    def visitActions(self, ctx):
        return self.visit(ctx.set_())

    def visitFluents(self, ctx):
        return self.visit(ctx.set_())

    def visitInitially(self, ctx):
        return self.visit(ctx.set_())

    def visitGoal(self, ctx):
        return self.visit(ctx.set_())

    def visitSet(self, ctx):
        elements = [self.visit(atom_ctx) for atom_ctx in ctx.atom()]
        return SetLiteral(elements=elements)

    def visitRules(self, ctx):
        return [self.visit(rule_ctx) for rule_ctx in ctx.rule_()]

    def visitCausedRule(self, ctx):
        return CausedRule(
            conditions=self.visit(ctx.set_()),
            effect=self.visit(ctx.atom()),
        )

    def visitCausesRule(self, ctx):
        return CausesRule(
            subject=self.visit(ctx.atom(0)),
            consequence=self.visit(ctx.atom(1)),
            conditions=self.visit(ctx.set_()),
        )

    def visitExecutableRule(self, ctx):
        return ExecutableRule(
            action=self.visit(ctx.atom()),
            conditions=self.visit(ctx.set_()),
        )

    def visitInitiallyRule(self, ctx):
        return InitiallyRule(fact=self.visit(ctx.atom()))

    def visitDeterminesRule(self, ctx):
        return DeterminesRule(
            action=self.visit(ctx.atom()),
            fluents=self.visit(ctx.set_()),
        )

    def visitOneofRule(self, ctx):
        return OneofRule(options=self.visit(ctx.set_()))

    def visitAtom(self, ctx):
        if ctx.INT():
            return IntegerAtom(value=int(ctx.INT().getText()))

        nested = ctx.atom()
        if nested:
            if ctx.getChild(0).getText() == "not":
                return NegatedAtom(
                    operand=self.visit(nested),
                )

            return FunctionCall(
                function=ctx.ID().getText(),
                argument=self.visit(nested),
            )

        return Identifier(name=ctx.ID().getText())


def build_ast(source: str) -> Program:
    """Parse an ADL source string and return the AST root."""

    stream = InputStream(source)
    lexer = ADLLexer(stream)
    tokens = CommonTokenStream(lexer)
    parser = ADLParser(tokens)
    tree = parser.prog()
    return ASTBuilder().visit(tree)

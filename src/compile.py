import sys

from src import ast


def ensure(condition, message):
    if not condition:
        sys.stderr.write(message + '\n')
        sys.exit(1)


class Compiler:
    def __init__(self):
        self.rules = []

    # -------------------- Builder Helpers

    def build(self) -> str:
        return '\n'.join(self.rules)

    def emit(self, rule: str):
        self.rules.append(rule + ".")

    def rule(self, head: str, body: list[str]) -> str:
        sep = ', '
        if len(body) > 2:
            sep = ',\n  '
        return f"{head} :- {sep.join(body)}"

    # -------------------- Common Relations

    def holds(self, fluent: str, time: str | int, path: str | int) -> str:
        return f"holds({fluent}, {time}, {path})"

    def constraint(self, body: list[str]) -> str:
        return f":- {', '.join(body)}"

    def possible(self, fluent: str, time: str | int, path: str | int) -> str:
        return f"possible({fluent}, {time}, {path})"

    def occurs(self, action: str, time: str | int, path: str | int) -> str:
        return f"occ({action}, {time}, {path})"

    def effect(self, fluent: str, time: str | int, path: str | int) -> str:
        return f"e({fluent}, {time}, {path})"

    def possibly_changes(self, fluent: str, time: str | int, path: str | int) -> str:
        return f"pc({fluent}, {time}, {path})"

    def time(self, time: str | int) -> str:
        return f"time({time})"

    def time1(self, time: str | int) -> str:
        return f"time1({time})"

    def path(self, path: str | int) -> str:
        return f"path({path})"

    def fluent(self, fluent: str) -> str:
        return f"fluent({fluent})"

    def action(self, action: str) -> str:
        return f"action({action})"

    def used(self, time: str | int, path: str | int) -> str:
        return f"used({time}, {path})"

    def goal(self, time: str | int, path: str | int) -> str:
        return f"goal({time}, {path})"

    def br(self, g: str, time: str | int, path1: str | int, path2: str | int) -> str:
        return f"br({g}, {time}, {path1}, {path2})"

    def new_br(self, path1: str | int, path2: str | int) -> str:
        return f"new_br({path1}, {path2})"

    def not_(self, atom: str) -> str:
        return f"not {atom}"

    # -------------------- Action compilation rules

    def compile_executable(self, rule: ast.ExecutableRule):
        action = rule.action.to_asp()
        head = self.possible(action, 'T', 'P')
        body = [
            self.time('T'),
            self.path('P'),
        ]

        conditions = rule.conditions.build()
        for condition in conditions:
            body.append(self.holds(condition, 'T', 'P'))

        self.emit(self.rule(head, body))

    def compile_causes(self, rule: ast.CausesRule):
        action = rule.subject.to_asp()
        consequence = rule.consequence.to_asp()
        conditions = rule.conditions.build()

        # effect (e/3) (just like holds/3)
        head = self.effect(consequence, 'T + 1', 'P')
        body = [
            self.time('T'),
            self.path('P'),
            self.occurs(action, 'T', 'P'),
        ]
        for condition in conditions:
            body.append(self.holds(condition, 'T', 'P'))
        self.emit(self.rule(head, body))

        # possibly holds (px/3)
        head = self.possibly_changes(consequence, 'T + 1', 'P')
        body = [
            self.time('T'),
            self.path('P'),
            self.occurs(action, 'T', 'P'),
            self.not_(self.holds(consequence, 'T', 'P'))
        ]
        for atom in rule.conditions.list():
            neg_condition = atom.neg().to_asp()
            body.append(self.not_(self.holds(neg_condition, 'T', 'P')))
        self.emit(self.rule(head, body))

    def compile_caused(self, rule: ast.CausedRule):
        # possibly changes (pc/3)
        effect = rule.effect.to_asp()
        head = self.possibly_changes(effect, 'T + 1', 'P')
        body = [
            self.time('T'),
            self.path('P'),
            self.not_(self.holds(effect, 'T', 'P'))
        ]
        for atom in rule.conditions.list():
            neg_condition = atom.neg().to_asp()
            body.append(self.not_(self.effect(neg_condition, 'T + 1', 'P')))

        for atom in rule.conditions.list():
            condition = atom.to_asp()
            extras = [self.possibly_changes(condition, 'T + 1', 'P')]
            self.emit(self.rule(head, body + extras))

        # e/3
        effect = rule.effect.to_asp()
        head = self.effect(effect, 'T + 1', 'P')
        body = [
            self.time('T'),
            self.path('P'),
        ]
        conditions = rule.conditions.build()
        for condition in conditions:
            body.append(self.effect(condition, 'T + 1', 'P'))
        self.emit(self.rule(head, body))

        # holds/3
        effect = rule.effect.to_asp()
        head = self.holds(effect, 'T1', 'P')
        body = [
            self.time1('T1'),
            self.path('P'),
        ]
        conditions = rule.conditions.build()
        for condition in conditions:
            body.append(self.holds(condition, 'T1', 'P'))
        self.emit(self.rule(head, body))

    def compile_determines(self, rule: ast.DeterminesRule):
        action = rule.action.to_asp()
        fluents = rule.fluents.build()

        # At least 1 outcome stays on the current path
        self.emit(self.constraint(
            body=[
                self.occurs(action, 'T', 'P'),
                *[self.not_(self.br(fluent, 'T', 'P', 'P')) for fluent in fluents]
            ]
        ))

        for fluent in fluents:
            # Choose exactly 1 destination for each possible sensing outcome
            self.emit(self.rule(
                head='{' + self.br(fluent, 'T', 'P', 'X') + ' : ' + self.new_br('P', 'X') + '} = 1',
                body=[
                    self.occurs(action, 'T', 'P'),
                ]
            ))

            # You cannot execute check if you already know the sensed fluent
            self.emit(self.constraint(
                body=[
                    self.occurs(action, 'T', 'P'),
                    self.holds(fluent, 'T', 'P')
                ]
            ))

    # -------------------- Compiler main

    def compile(self, program: ast.Program) -> str:
        actions = program.actions.build()
        fluents = program.fluents.build()
        initial_state = program.initial_state.build()
        goal_state = program.goal_state.build()

        for action in actions:
            self.emit(self.action(action))

        for fluent in fluents:
            self.emit(self.fluent(fluent))

        self.emit('time(1..h)')
        self.emit('time1(1..h+1)')
        self.emit('path(1..w)')

        self.emit(self.rule(
            head='literal(F)',
            body=['fluent(F)']
        ))
        self.emit(self.rule(
            head='literal(neg(F))',
            body=['fluent(F)']
        ))

        self.emit(self.rule(
            head='contrary(F, neg(F))',
            body=['fluent(F)']
        ))
        self.emit(self.rule(
            head='contrary(neg(F), F)',
            body=['fluent(F)']
        ))

        self.emit(self.used(1, 1))  # Start at (1, 1)
        for fluent in initial_state:
            '''
            TODO: need to handle negatives!

            ensure(fluent in fluents,
                   f"Fluent {fluent} is used in the initial state but is not declared")
            '''

            self.emit(self.holds(fluent, 1, 1))

        for rule in program.rules:
            self.emit('\n% ' + str(rule))

            if isinstance(rule, ast.ExecutableRule):
                self.compile_executable(rule)

            elif isinstance(rule, ast.CausesRule):
                self.compile_causes(rule)

            elif isinstance(rule, ast.CausedRule):
                #print(rule)
                self.compile_caused(rule)

            elif isinstance(rule, ast.OneofRule):
                # Sugar over causes. Only one of the options is true at any given time
                options = rule.options.list()

                # For every pair of literals g and g′ in θ, g != g′, the theory contains the static
                # causal law, caused({g}, ¬g′)
                for i, g in enumerate(options):
                    for j, g_ in enumerate(options):
                        if i != j:
                            self.compile_caused(ast.CausedRule(ast.SetLiteral([g]), ast.NegatedAtom(g_)))
                            #print(ast.CausedRule(ast.SetLiteral([g]), ast.NegatedAtom(g_)))

                # For every literal g in θ, the theory contains the static causal law,
                # caused({¬g′ | g′ ∈ θ \ {g}}, g)
                for i, g in enumerate(options):
                    others = []
                    for j, g_ in enumerate(options):
                        if i != j:
                            others.append(ast.NegatedAtom(g_))

                    self.compile_caused(ast.CausedRule(ast.SetLiteral(others), g))
                    #print(ast.CausedRule(ast.SetLiteral(others), g))

            elif isinstance(rule, ast.DeterminesRule):
                self.compile_determines(rule)

        # goal(T1,P) :- time1(T1), path(P), holds(locked,T1,P).

        # Goal representation
        self.emit(self.rule(
            head=self.goal('T1', 'P'),
            body=[
                self.time1('T1'),
                *[self.holds(goal, 'T1', 'P') for goal in goal_state]
            ]
        ))

        self.rules.append('''
            %%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%
            % Domain independent transition rules (same as smodels)
            %%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%

            % effects win
            holds(L,T+1,P) :- time(T), path(P), literal(L), e(L,T+1,P).

            % inertia (blocked by pc of the contrary)
            holds(L,T+1,P) :- time(T), path(P), literal(L),
                  holds(L,T,P),
                  contrary(L,L1),
                  not pc(L1,T+1,P).

            %%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%
            % Branching constraints / propagation
            %%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%

            % Cannot branch “into the same later path” from two different earlier paths
            :- time(T), path(P1), path(P2), path(P),
               P1 < P2, P2 < P,
               br(G1,T,P1,P),
               br(G2,T,P2,P).

            % From one origin path, different outcomes cannot go to the same destination
            :- time(T), path(P1), path(P),
               G1 != G2,
               P1 <= P,
               br(G1,T,P1,P),
               br(G2,T,P1,P).

            % if something branches into P at time T, then P wasn’t already used at time T
            :- time(T), path(P1), path(P),
               P1 < P,
               br(G,T,P1,P),
               used(T,P).

            % paths created by branching become used
            used(T+1,P) :- time(T), path(P1), path(P),
                           P1 < P, br(G,T,P1,P).

            % sensed outcome holds on the branched path
            holds(G,T+1,P) :- time(T), path(P1), path(P),
                              P1 <= P, br(G,T,P1,P).

            % inherit all literals from origin path to newly created branch paths
            holds(L,T+1,P) :- time(T), path(P1), path(P), literal(L),
                              P1 < P, br(G,T,P1,P),
                              holds(L,T,P1).

            %%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%
            % Generate action occurrences
            %%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%
            { occ(A,T,P) : action(A) } = 1 :- time(T), path(P), used(T,P), not goal(T,P).
            :- time(T), path(P), occ(A,T,P), not possible(A,T,P).

            %%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%
            % used propagates forward in time on the same path (same as smodels)
            %%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%
            used(T+1,P) :- time(T), path(P), used(T,P).

            %%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%
            % Goal representation
            %%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%

            goal(T1,P) :- time1(T1), path(P),
                          contrary(L,L1),
                          holds(L,T1,P),
                          holds(L1,T1,P).

            :- path(P), used(h+1,P), not goal(h+1,P).

            %%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%
            % Branch target generator
            %%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%
            new_br(P,X) :- path(P), path(X), P <= X.

            %%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%

            #show occ/3.
            #show br/4.
        '''.replace('            ', ''))

        return self.build()

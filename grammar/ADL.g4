grammar ADL;

prog: actions fluents rules initially goal ;

actions: 'actions' set '.' ;

fluents: 'fluents' set '.' ;

initially: 'initially' set '.' ;

goal: 'goal' set '.' ;

set: '{' (atom (',' atom)*)? '}' ;

rules: rule* ;

rule: 'caused' '(' set ',' atom ')' '.'            #causedRule
    | 'causes' '(' atom ',' atom ',' set ')' '.'   #causesRule
    | 'executable' '(' atom ',' set ')' '.'        #executableRule
    | 'initially' '(' atom ')' '.'                 #initiallyRule
    | 'determines' '(' atom ',' set ')' '.'        #determinesRule
    | 'oneof' '(' set ')' '.'                      #oneofRule
    ;

atom: ID
    | INT
    | ID '(' atom ')'
    | 'not' atom
    ;

ID  :   [a-z_]+ ;
INT :   [0-9]+ ;
WS  :   [ \t\r\n]+ -> skip ;

COMMENT : '%' (~[\n])* '\n' -> skip ;

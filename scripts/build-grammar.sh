#!/usr/bin/env ysh

rm -rf src/generated
java -jar .tools/antlr-4.13.2-complete.jar -Dlanguage=Python3 -visitor -o src/generated grammar/ADL.g4

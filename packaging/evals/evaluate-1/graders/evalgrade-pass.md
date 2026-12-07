---
type: regex
target: trace
pattern: '^(?![\s\S]*EVALGRADE: (FAIL|ERROR))[\s\S]*EVALGRADE: PASS'
match: contains
---

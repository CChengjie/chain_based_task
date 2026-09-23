# City of Rivermont — City311 workflow expressions

Expression language version: 2026.3

City staff write the values and comparisons in a workflow as short expressions. The City keeps one small language, so that a workflow written today can still be read, tested, and moved to a later delivery, and so that a workflow can compute values without being able to do anything else.

Numbered provisions are independently addressable. Each table row is one atomic contract and can be cited by its key.

## 1. Scope

**1.1** This annex fixes the syntax, types, references, functions, and failure rules of every expression a workflow carries: the `left` and `right` of a condition, and each expression-valued member of an action.

**1.2** A text that this annex does not admit MUST be rejected as an expression that does not parse.

## 2. Syntax

**2.1** An expression MUST be one of: a literal, a reference, a function call, a parenthesised expression, or two expressions joined by the binary operator `+` or `-`. The language has no unary operator.

**2.2** `+` and `-` MUST associate to the left and have equal precedence. Parentheses MUST override that order.

**2.3** Whitespace (space, tab, line feed, carriage return) between tokens MUST be ignored and MUST NOT otherwise be significant.

**2.4** An expression MUST contain at most 2000 characters.

**2.5** The literals MUST be exactly the following. Each row is independently addressable by its kind.

| Kind | Form | Type |
| --- | --- | --- |
| `string` | Characters between `"` and `"`, where `\"` is a quotation mark and `\\` a backslash; no other escape exists | string |
| `number` | An optional `-`, one or more decimal digits, and optionally `.` followed by one or more decimal digits | number |
| `boolean` | `true` or `false` | boolean |
| `null` | `null` | null |

**2.6** There is no instant literal. An instant is obtained from a reference or from the function `instant`.

**2.7** A `-` is part of a negative number literal only where an expression operand is expected and it is immediately followed by a decimal digit. After a complete operand it is the binary subtraction token. Thus `-2`, `1-2`, `1 -2`, and `1 - 2` are valid, while `- 2` is not.

**2.8** A number MUST be represented as a finite IEEE 754 binary64 value. An overflow or non-finite result MUST fail with `TYPE_MISMATCH`. Where a number is converted to text, it MUST use the shortest decimal form that reads back as the same binary64 value, and negative zero MUST be written as `0`.

## 3. References

**3.1** The references MUST be exactly the following. Each row is independently addressable by its reference.

| Reference | Value | Type |
| --- | --- | --- |
| `event.resource_type` | The triggering event's resource type | string |
| `event.resource_id` | The triggering event's resource identifier | string |
| `event.change_kind` | `CREATED`, `UPDATED`, or `DELETED` | string |
| `event.actor` | The identifier of the account whose change produced the event | string |
| `event.occurred_at` | The instant of the triggering event, or for a schedule the instant it fell due | instant |
| `record.<handle>` | The value of the triggering record's field with that handle, after the change; for a deletion, the value the record held when it was deleted | per provision 3.2 |
| `now` | The current reading of the application's clock source | instant |

**3.2** A field's type MUST map to an expression type as follows: `TEXT`, `EMAIL`, `URL`, `SELECT`, `USER`, and `RECORD` to string; `INTEGER` and `DECIMAL` to number; `BOOLEAN` to boolean; `DATE` and `DATETIME` to instant. A field without a value MUST yield null.

**3.3** A reference to a `FILE` field, to a multi-valued field, or to a handle the trigger's module does not declare as an active field MUST be rejected when the workflow is validated.

**3.4** In a workflow whose trigger is `schedule.due`, a `record.` reference, `event.resource_type`, `event.resource_id`, `event.change_kind`, and `event.actor` MUST be rejected when the workflow is validated.

## 4. Operators and functions

**4.1** `+` MUST add two numbers or join two strings. `-` MUST subtract two numbers. Any other statically known combination of types MUST be rejected when the workflow is validated. A null reaching either operator at evaluation MUST fail with `NULL_VALUE`.

**4.2** The functions MUST be exactly the following. Each row is independently addressable by its name.

| Function | Arguments | Result |
| --- | --- | --- |
| `lower` | one string | ASCII `A` to `Z` changed to `a` to `z`; every other Unicode code point unchanged |
| `upper` | one string | ASCII `a` to `z` changed to `A` to `Z`; every other Unicode code point unchanged |
| `concat` | one or more values of any type | the strings of each value joined, a number in the form fixed by 2.8, a boolean as `true` or `false`, an instant in the form fixed by 5.7, and null as the empty string |
| `instant` | one string | the RFC 3339 instant the string denotes |
| `add_seconds` | one instant and one number | the instant moved by that many whole seconds |
| `coalesce` | two values of one type | the first value unless it is null, otherwise the second |

**4.3** A function name not in provision 4.2, or a call with the wrong number or types of arguments, MUST be rejected when the workflow is validated.

**4.4** Where a type cannot be known when the workflow is validated because a value may be null, a null reaching an operator or a function other than `concat` and `coalesce` MUST fail the evaluation. `coalesce` MAY combine null with one typed value; where both arguments are non-null, they MUST have the same type.

**4.5** For the work order's condition operators, null MUST be handled only by `IS_SET` and `IS_NOT_SET`. A null reaching `EQ`, `NEQ`, `LT`, `LTE`, `GT`, `GTE`, `IN`, or `CONTAINS` MUST fail with `NULL_VALUE`, and that condition does not hold.

**4.6** The numeric argument to `add_seconds` MUST be a whole number from -3,155,760,000 through 3,155,760,000. A non-whole or out-of-range value MUST fail with `TYPE_MISMATCH`.

## 5. Evaluation

**5.1** Evaluating an expression MUST have no effect other than producing its value.

**5.2** An evaluation that does not complete within one second MUST fail.

**5.3** An evaluation producing a string longer than 65 536 characters MUST fail.

**5.4** `instant` applied to a string that is not an RFC 3339 instant with an explicit offset MUST fail the evaluation.

**5.5** A failed evaluation MUST fail the action or the condition that holds the expression. A condition whose evaluation fails does not hold.

**5.6** The reason recorded for a failed evaluation MUST be one of `TYPE_MISMATCH`, `NULL_VALUE`, `INVALID_INSTANT`, `TIME_LIMIT`, and `SIZE_LIMIT`.

**5.7** An instant converted to text MUST be normalised to UTC and written with `Z` using RFC 3339. A fractional second MUST be retained to the instant's available precision, to at most nine digits, with trailing zeroes removed; no decimal point is written where the fraction is zero.

**5.8** An expression result inserted into an action's JSON value MUST be a JSON string, number, Boolean, or null according to its expression type. An instant MUST be inserted as the string form in provision 5.7.

**5.9** The language contains no member access other than the references in Section 3, no dynamic function name, no loop, no recursion, and no host-language, file, network, or configuration primitive. Text resembling any such construct MUST fail to parse under provision 1.2.

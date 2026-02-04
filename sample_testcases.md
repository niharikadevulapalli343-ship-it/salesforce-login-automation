# Generated Test Cases - User Login Feature

## Requirement
User should be able to login with email and password. Account should be locked after 3 failed attempts.

---

## TC001: Successful Login

| Attribute | Value |
|-----------|-------|
| **ID** | TC001 |
| **Title** | Successful Login |
| **Priority** | High |
| **Type** | Functional |
| **Description** | Verify user can login with valid credentials |

**Preconditions:**
User account exists and is active

**Test Steps:**
1. Navigate to login page
2. Enter valid email
3. Enter valid password
4. Click Login button

**Expected Result:**
User is logged in and redirected to dashboard

---

## TC002: Invalid Password

| Attribute | Value |
|-----------|-------|
| **ID** | TC002 |
| **Title** | Invalid Password |
| **Priority** | High |
| **Type** | Negative |
| **Description** | Verify login fails with invalid password |

**Preconditions:**
User account exists

**Test Steps:**
1. Navigate to login page
2. Enter valid email
3. Enter invalid password
4. Click Login button

**Expected Result:**
Error message displayed: 'Invalid credentials'

---

## TC003: Empty Password Field

| Attribute | Value |
|-----------|-------|
| **ID** | TC003 |
| **Title** | Empty Password Field |
| **Priority** | Medium |
| **Type** | Validation |
| **Description** | Verify validation for empty password |

**Preconditions:**
User is on login page

**Test Steps:**
1. Enter valid email
2. Leave password field empty
3. Click Login button

**Expected Result:**
Validation error: 'Password is required'

---

## TC004: Account Lock After 3 Failed Attempts

| Attribute | Value |
|-----------|-------|
| **ID** | TC004 |
| **Title** | Account Lock After 3 Failed Attempts |
| **Priority** | High |
| **Type** | Security |
| **Description** | Verify account locks after 3 failed login attempts |

**Preconditions:**
User account exists and is active

**Test Steps:**
1. Navigate to login page
2. Enter valid email
3. Enter wrong password (Attempt 1)
4. Click Login - verify error
5. Enter wrong password again (Attempt 2)
6. Click Login - verify error
7. Enter wrong password again (Attempt 3)
8. Click Login - verify account locked message

**Expected Result:**
Account is locked after 3 failed attempts, message shows lockout duration

---

## TC005: SQL Injection Attempt in Password

| Attribute | Value |
|-----------|-------|
| **ID** | TC005 |
| **Title** | SQL Injection Attempt in Password |
| **Priority** | High |
| **Type** | Security |
| **Description** | Verify SQL injection protection in password field |

**Preconditions:**
User is on login page

**Test Steps:**
1. Navigate to login page
2. Enter valid email
3. Enter SQL injection string: ' OR '1'='1
4. Click Login button

**Expected Result:**
Login fails, no database error exposed, generic error message shown

---


# Generated Test Cases

## TC001: Successful login with valid credentials

**Description:** Verify user can login with valid email and password

**Priority:** High | **Type:** Functional

**Preconditions:** User account exists with valid email and password

**Test Steps:**
1. Go to login page
2. Enter valid email
3. Enter valid password
4. Click login

**Expected Result:** User is logged in successfully

---

## TC002: Account lock after 3 failed attempts

**Description:** Verify account locks after 3 incorrect login attempts

**Priority:** High | **Type:** Functional

**Preconditions:** User account exists with valid email and password

**Test Steps:**
1. Go to login page
2. Enter valid email
3. Enter incorrect password
4. Click login
5. Repeat steps 2-4 two more times

**Expected Result:** Account is locked after 3 failed attempts

---

## TC003: Invalid email format

**Description:** Verify error message is displayed for invalid email format

**Priority:** Medium | **Type:** Negative

**Preconditions:** User account exists with valid email and password

**Test Steps:**
1. Go to login page
2. Enter invalid email format
3. Enter valid password
4. Click login

**Expected Result:** Error message is displayed indicating invalid email format

---

## TC004: Password boundary value analysis

**Description:** Verify password with minimum and maximum length

**Priority:** Low | **Type:** Boundary

**Preconditions:** User account exists with valid email and password

**Test Steps:**
1. Go to login page
2. Enter valid email
3. Enter password with minimum length
4. Click login
5. Repeat steps 1-4 with maximum length password

**Expected Result:** User is logged in successfully with minimum and maximum length passwords

---

## TC005: SQL injection attack

**Description:** Verify system is secure against SQL injection attacks

**Priority:** High | **Type:** Security

**Preconditions:** User account exists with valid email and password

**Test Steps:**
1. Go to login page
2. Enter valid email
3. Enter password with SQL injection payload
4. Click login

**Expected Result:** System prevents SQL injection attack and displays error message

---


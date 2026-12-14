# PAWgress – Pet Rehabilitation Management System
## Technical Documentation – CS 26 Exam 3 (Weeks 6–7)

## 1. Project Information

| Field | Details |
|---|---|
| Project title | PAWgress – Pet Rehabilitation Management System |
| Student | [Student Name / Group Members] |
| Course | CS 26 – Software Development Fundamentals |
| Examination | Exam 3 – Technical Documentation |
| Development tools | Python 3, Tkinter/ttk, SQLite (`sqlite3`) |
| Application type | Local desktop application |
| Main source file | `PAWgress - python(4).py` |
| Submission date | [Submission Date] |

This documentation describes the submitted Python implementation. Code excerpts are taken from the source or reformatted for readability. The test results distinguish verified database/callback behavior, student-supplied GUI screenshot evidence, and workflows that still require manual testing.

## 2. System Overview, Objectives, and Requirements

### 2.1 Problem Description

Pet owners undergoing a rehabilitation program for their pets may have difficulty keeping track of therapy activities, appointments, wellness information, personal care notes, and rehabilitation expenses when these details are recorded separately. PAWgress provides a centralized desktop application where pet owners can access and manage their pets' information and monitor recorded rehabilitation activities.

The system primarily focuses on the customer or pet owner's perspective because owners are responsible for following care instructions and monitoring their pets between clinic visits. The application also provides a separate local billing mode for a trusted operator to create bills and confirm received payments. It does not replace veterinary assessment or provide a complete clinic management system.

### 2.2 Intended Users

- **Pet owners (primary users):** Create an account, manage one or more pet profiles, view recorded therapy plans and appointments, track activity completion, add personal care notes, and submit payment information.
- **Trusted local billing operator (secondary user):** Create bills, view submitted payment information, and manually confirm received payments through the separate billing mode.

### 2.3 Objectives

1. Provide an accessible, customer-centered graphical interface for managing pet rehabilitation information.
2. Implement create, read, update, and delete (CRUD) operations for pet profiles, including support for multiple pets per owner.
3. Display recorded therapy activities, completion progress, wellness history, schedules, and personal care notes.
4. Store account and payment information persistently using SQLite and support Cash and GCash payment-information submission.
5. Validate user inputs, protect stored passwords through salted hashing, and provide understandable feedback for invalid operations.

### 2.4 Functional Requirements

| ID | Requirement | Actual implementation |
|---|---|---|
| FR-01 | Register and authenticate pet owners | `auth()`, `digest()`, `load()`, `save_account()` |
| FR-02 | Add pet profiles | `edit_pet()` appends a new pet to the account record |
| FR-03 | View and select pets | `render_profile()`, `pet()`, `select()` |
| FR-04 | Update pet and owner information | `edit_pet(existing)`, `edit_owner()`, `save()` |
| FR-05 | Remove a pet with confirmation | `remove()` removes the selected pet and its nested information |
| FR-06 | View therapy activities and mark or undo completion | `render_therapy()`, `toggle()` |
| FR-07 | View progress and recorded wellness history | `render_progress()` and `bar()` |
| FR-08 | View recorded appointments and reminders | `render_appointments()`, `alerts()` |
| FR-09 | Add and view personal care notes | `add_note()`, `notes()` |
| FR-10 | Display outstanding bills and payment history | `render_payments()`, `demo_bill()`, `bills()` |
| FR-11 | Submit or change payment information | `pay()`, `choose_payment()`; Cash and GCash |
| FR-12 | Create and verify bills in local billing mode | `billing()` and its nested `create()` and `verify()` callbacks |
| FR-13 | Validate input and display feedback | `ensure()`, `required()`, `BaseGUI.form()`, `auth()` and payment-class validation |
| FR-14 | Log out | `logout()` resets the current session and returns to sign-in |

Therapy plans, wellness logs, and appointments are displayed if records already exist. The submitted customer interface does not create or prescribe therapy plans, enter wellness logs, or book appointments, and the billing mode does not provide these clinical data-entry functions.

### 2.5 Input–Process–Output

| Input | Process | Output |
|---|---|---|
| Full name, email, password, confirmation | Validate registration, generate salt, hash password, save account | Account created; return to sign-in |
| Email and password | Load account; hash entered password and compare | Home dashboard or sign-in error |
| Pet name, species, breed, age in years/months, condition | Validate required fields, species and age; save JSON record | New or updated pet profile |
| Selected pet | Update active pet index and refresh Home | Rehabilitation information for selected pet |
| Remove action and confirmation | Remove pet from list and adjust active index | Updated pet list |
| Recorded therapy activity and completion action | Toggle completion flag; calculate completed percentage | Updated therapy and progress display |
| Personal care note | Validate text; append date, author and note | Saved personal note |
| Existing appointment and wellness records | Sort and display stored information | Schedule, reminders and wellness history |
| Selected bill, Cash payer name or GCash receipt details | Validate fields; update payment method, reference and status | Payment information saved as Pending |
| Operator-entered customer, service, amount and pet name | Validate amount; insert payment row | New Unpaid bill |
| Operator confirmation of a pending payment | Set status to Paid and record timestamp | Updated payment status and outstanding balance on refresh |

## 3. OOP Design

### 3.1 Class Structure

```text
ABC (Python standard library)
└── PaymentMethod (abstract base class)
    ├── CashPayment
    └── GCashPayment

BaseGUI
└── App
    ├── Customer interface (default)
    └── Local billing utility (--billing)

METHODS dictionary → CashPayment and GCashPayment objects
choose_payment() → selected object's validate() → SQLite
App → module-level database and utility functions → SQLite
```

**Explanation:** The latest source defines five custom classes. `PaymentMethod` establishes shared payment behavior; its two subclasses implement method-specific validation. `BaseGUI` provides reusable forms and cards, and `App` inherits these methods to implement the application workflows. Database operations remain module-level functions. Pet profiles are dictionaries inside the account JSON, not separate classes. The design combines object-oriented and procedural programming.

### 3.2 Class Responsibilities

| Class / component | Key attributes / data | Important methods | Responsibility |
|---|---|---|---|
| `PaymentMethod` | Private `__fields`; read-only `fields` property | `__init__()`, abstract `validate()` | Define required payment fields and shared validation |
| `CashPayment` | Inherited payment fields | `validate()` | Validate Cash payer information using the shared rules |
| `GCashPayment` | Inherited payment fields | `validate()` | Validate GCash information, including four numeric mobile digits |
| `BaseGUI` | Uses `self.root` and `self.body` supplied by `App` | `form()`, `card()` | Build reusable pop-up forms and display cards |
| `App` | `self.root`, `self.accounts`, `self.data`, `self.page`, `self.nav`, `self.body`, `self.canvas` | `__init__()`, `auth()`, `show()`, `save()`, `edit_pet()`, `billing()` | Manage GUI, session and workflows; inherit forms and cards |
| Module-level database functions (not a class) | SQLite connection and records | `connect()`, `init()`, `load()`, `save_account()`, `bills()`, `demo_bill()`, `choose_payment()` | Database access and persistence |
| Module-level utilities (not a class) | Input values, passwords, amounts and widget arguments | `ensure()`, `required()`, `digest()`, `money()`, `age_parts()`, `label()`, `button()`, `bar()` | Validation, formatting and widget construction |

### 3.3 Classes, Constructors, and Objects

A class defines the structure and behavior of an object. The `PaymentMethod.__init__()` initializer stores the payment field definitions as a tuple. The `App.__init__()` initializer creates the database, loads existing accounts, initializes the session, and configures the GUI. The following excerpts are reformatted from the latest source.

```python
from abc import ABC, abstractmethod

class PaymentMethod(ABC):
    def __init__(self, fields):
        self.__fields = tuple(fields)

    fields = property(lambda self: self.__fields)

    @abstractmethod
    def validate(self, values):
        details = {key: required(values.get(title, '').strip())
                   for key, title in self.__fields}
        ensure(all(len(v) <= 100 for v in details.values()),
               'Maximum 100 characters per field.')
        return details

class CashPayment(PaymentMethod):
    def validate(self, values):
        return super().validate(values)

class GCashPayment(PaymentMethod):
    def validate(self, values):
        details = super().validate(values)
        ensure(len(details['last4']) == 4 and
               details['last4'].isascii() and details['last4'].isdigit(),
               'Enter exactly four numeric digits.')
        return details

METHODS = {
    'Cash': CashPayment([('payer_name', 'Payer name')]),
    'GCash': GCashPayment([
        ('payer_name', 'GCash sender name'),
        ('last4', 'Mobile number (last 4 digits)'),
        ('reference', 'GCash transaction reference')
    ])
}
```

`METHODS` contains two concrete payment objects. They share the same interface but have different field requirements and validation behavior.

```python
class App(BaseGUI):
    def __init__(self, billing=False):
        init()
        self.accounts = load()
        self.data = {'owner': '', 'email': '', 'pets': [], 'active': 0}
        self.root = tk.Tk()
        self.root.title('PAWgress | Pet Rehabilitation')
        if sys.platform == 'win32':
            self.root.state('zoomed')
        elif sys.platform.startswith('linux'):
            self.root.attributes('-zoomed', True)
        else:
            self.root.geometry('1000x750')
        self.root.minsize(410, 480)
        self.root.configure(bg=BG)
        if billing:
            self.billing()
            return
        self.build_dashboard()
        self.root.bind('<MouseWheel>', lambda e: self.canvas.yview_scroll(
            -int(e.delta / 120), 'units') if self.app.winfo_ismapped() else None)
        self.auth()
```

The platform-dependent conditional expression in the source is expanded above for readability. The entry point creates an `App` object and starts its event loop:

```python
if __name__ == '__main__':
    try:
        App('--billing' in sys.argv).root.mainloop()
    except (sqlite3.Error, OSError) as e:
        messagebox.showerror('PAWgress startup failed', str(e))
```

### 3.4 Encapsulation

`PaymentMethod` stores its field configuration in `self.__fields`. The double underscore uses Python name mangling to discourage direct access. The read-only `fields` property exposes an immutable tuple without providing a setter. This is an actual example of encapsulation in the latest code, not a security boundary.

```python
def __init__(self, fields):
    self.__fields = tuple(fields)

fields = property(lambda self: self.__fields)
```

`App` also groups its state and operations through methods such as `pet()`, `select()`, `edit_pet()` and `save()`. Its session attributes are public, so they do not have the same data-hiding mechanism as the payment field configuration.

### 3.5 Inheritance

`CashPayment` and `GCashPayment` inherit the field initialization and shared validation behavior from `PaymentMethod`. Both call `super().validate(values)` to reuse required-field and maximum-length checks. GCash adds an extra check for the last four mobile digits.

`App` inherits `form()` and `card()` from `BaseGUI`, allowing account editing, pet registration, personal care notes, payment entry and other screens to use the same interface-building logic. `BaseGUI` does not define a separate initializer; `App` supplies the window and body attributes used by these inherited methods.

### 3.6 Polymorphism and Abstraction

**Polymorphism:** Both payment subclasses override `validate()`. The selected object determines which validation behavior runs, without the caller needing a separate Cash or GCash validation branch.

```python
# From choose_payment():
ensure(method in METHODS, 'Choose Cash or GCash.')
details = METHODS[method].validate(values)
```

**Abstraction:** `PaymentMethod` inherits from `ABC` and declares `validate()` with `@abstractmethod`. The base class cannot be instantiated directly. Its concrete subclasses must implement the method, while being able to call the shared implementation through `super()`. The GUI uses the common `fields` property to build the appropriate payment form:

```python
# Field definition expression inside App.pay():
[(title, details.get(key, '')) for key, title in METHODS[m].fields]
```

The same GUI and payment-update workflow therefore handles both payment types. A future payment method would require a new implementation and corresponding integration changes; the current customer interface supports Cash and GCash only.

## 4. SQLite Database Design

### 4.1 Database Overview

**Database file:** `database/pawgress.db` (created next to the Python file inside the `database` folder).

**User-defined tables:** `accounts`, `payments`.

The `accounts` table contains a unique email and a JSON record holding account and pet information. The `payments` table stores billing data in relational columns. Each payment references an account through its email address.

```text
accounts (1) ─────────────── (0..many) payments
  email (PK)                            id (PK)
  record (JSON text)                    email (FK)
    └── data                            description
        └── pets[]                      pet_name (text)
            ├── tasks[]                 amount_cents
            ├── logs{}                  status, method, ...
            ├── appointments[]
            └── notes[]
```

**Design note:** The actual database contains two application-defined tables, not separate tables for pets, therapy, appointments, wellness or notes. Pet names in payments are text fields, not foreign keys to a pet table. SQLite may also create its internal `sqlite_sequence` table for the auto-incrementing ID; this is not an application-defined table.

### 4.2 Data Dictionary

**Table: `accounts`**

| Column | SQLite type | Constraint | Purpose |
|---|---|---|---|
| `email` | TEXT | PRIMARY KEY | Unique account email and payment relationship key |
| `record` | TEXT | NOT NULL | Serialized JSON containing salt, password hash, owner and pet information |

**Account JSON structure**

| Key / path | Data type | Purpose |
|---|---|---|
| `salt` | String | Random hexadecimal password salt |
| `password` | String | PBKDF2-HMAC-SHA256 password digest |
| `data.owner`, `data.email` | String | Owner name and email |
| `data.pets` | List | All pet records belonging to the owner |
| `data.active` | Integer | Index of the selected pet |
| Pet `name`, `species`, `breed`, `condition` | String | Pet profile details |
| Pet `age`, `age_months` | String, integer | Age in years and additional months |
| Pet `tasks` | List | Recorded therapy activities and completion flags |
| Pet `logs` | Dictionary | Date-keyed wellness records (Mood, Mobility, Notes, Energy, Appetite) |
| Pet `appointments` | List | Recorded appointment name, date/time and clinic |
| Pet `notes` | List | Personal notes with date, author and text |
| Pet `medication`, `med_days` | String, list | Initialized fields; no medication-management GUI is implemented |

**Table: `payments`**

| Column | SQLite type | Constraint / default | Purpose |
|---|---|---|---|
| `id` | INTEGER | PRIMARY KEY AUTOINCREMENT | Unique bill identifier |
| `email` | TEXT | NOT NULL, FOREIGN KEY → `accounts.email` | Customer who owns the bill |
| `description` | TEXT | NOT NULL | Service or charge description |
| `pet_name` | TEXT | NOT NULL, DEFAULT `''` | Associated pet name as text |
| `amount_cents` | INTEGER | NOT NULL, CHECK > 0 | Amount in centavos |
| `method` | TEXT | Nullable; CHECK Cash, GCash, Bank Transfer or Card | Selected payment method; GUI supports Cash and GCash only |
| `reference` | TEXT | NOT NULL, DEFAULT `''` | Transaction reference |
| `status` | TEXT | NOT NULL, DEFAULT `Unpaid`; CHECK Unpaid, Pending or Paid | Payment state |
| `created_at` | TEXT | DEFAULT CURRENT_TIMESTAMP | Bill creation timestamp |
| `paid_at` | TEXT | Nullable | Timestamp when operator confirms payment |
| `payment_details` | TEXT | NOT NULL, DEFAULT `'{}'` | JSON containing payer name and, for GCash, last four mobile digits |

Amounts are stored as integer centavos to avoid floating-point currency rounding. For example, `150000` represents ₱1,500.00. The `money()` function formats the displayed amount.

### 4.3 Creating Tables

The `connect()` function automatically creates the database directory, opens the SQLite file, enables foreign keys and configures named row access.

```python
def connect():
    path = Path(__file__).parent / 'database' / 'pawgress.db'
    path.parent.mkdir(exist_ok=True)
    db = sqlite3.connect(path)
    db.row_factory = sqlite3.Row
    db.execute('PRAGMA foreign_keys=ON')
    return db
```

The SQL statements below are executed by `init()` (formatted for readability):

```sql
CREATE TABLE IF NOT EXISTS accounts (
    email TEXT PRIMARY KEY,
    record TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS payments (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    email TEXT NOT NULL REFERENCES accounts(email),
    description TEXT NOT NULL,
    pet_name TEXT NOT NULL DEFAULT '',
    amount_cents INTEGER NOT NULL CHECK(amount_cents > 0),
    method TEXT CHECK(method IN ('Cash','GCash','Bank Transfer','Card')),
    reference TEXT NOT NULL DEFAULT '',
    status TEXT NOT NULL DEFAULT 'Unpaid'
        CHECK(status IN ('Unpaid','Pending','Paid')),
    created_at TEXT DEFAULT CURRENT_TIMESTAMP,
    paid_at TEXT,
    payment_details TEXT NOT NULL DEFAULT '{}'
);
```

`init()` also checks the columns of an existing `payments` table using `PRAGMA table_info(payments)` and adds `payment_details` if it is missing. This permits startup with an older compatible database schema. No separate SQL installation script, MySQL server or XAMPP is needed for this Python version.

### 4.4 CRUD Operations

| Operation | Application feature | Actual persistence mechanism |
|---|---|---|
| Create | Register account, add pet, add personal note, create bill | `INSERT` / append to JSON then save |
| Read | Sign in, view pets, therapy, schedules, notes and payments | `SELECT` / decode account JSON |
| Update | Edit profile, select pet, toggle activity, change payment method, verify payment | JSON modification followed by UPSERT or SQL `UPDATE` |
| Delete | Remove pet and its nested data after confirmation | `items.pop(i)` followed by account UPSERT |

**Create / Update – account persistence:**

```python
def save_account(email, record):
    with connect() as db:
        db.execute(
            'INSERT INTO accounts VALUES (?,?) '
            'ON CONFLICT(email) DO UPDATE SET record=excluded.record',
            (email, json.dumps(record)))
```

The UPSERT statement inserts a new account or updates its JSON record when the email already exists. Registration separately checks whether the email is already registered.

**Read – retrieve account records:**

```python
def load():
    with connect() as db:
        return {r['email']: json.loads(r['record'])
                for r in db.execute('SELECT * FROM accounts')}
```

**Update – payment state:** `choose_payment()` first checks the method with `ensure()` and calls `METHODS[method].validate(values)`, then uses a parameterized SQL statement to set the chosen payment method, reference, JSON details and Pending status. Its `WHERE` clause restricts the update to the specified account, bill ID and a bill not already Paid.

```sql
UPDATE payments
SET method=?, reference=?, payment_details=?, status='Pending'
WHERE id=? AND email=? AND status!='Paid';
```

**Delete – pet profile:**

```python
def remove(self, items, i):
    if messagebox.askyesno('Confirm removal',
                           'Delete this item and its associated data?'):
        items.pop(i)
        self.data['active'] = max(0, min(
            self.data['active'] - (i < self.data['active']), len(items) - 1))
        self.save()
```

Deleting a pet removes the nested pet record and saves the updated account JSON. It does not execute a SQL `DELETE` statement or delete account/payment rows. Existing bills remain even if a pet is removed. Therefore, full CRUD is demonstrated for pet profiles at the application level; direct SQL deletion of accounts or payments is not implemented.

### 4.5 Transaction Handling During Payment Operations

When a registered owner with at least one pet opens Payments, `demo_bill()` checks whether the account already has any payment rows. The default demo charge is ₱1,500.00.

```python
def demo_bill(email):
    with connect() as db:
        db.execute('BEGIN IMMEDIATE')
        account = db.execute('SELECT record FROM accounts WHERE email=?',
                             (email,)).fetchone()
        pets = json.loads(account['record'])['data']['pets'] if account else []
        if pets and DEFAULT_CENTS and not db.execute(
                'SELECT 1 FROM payments WHERE email=?', (email,)).fetchone():
            db.execute('INSERT INTO payments(email,description,pet_name,amount_cents) '
                       'VALUES (?,?,?,?)',
                       (email, 'Demo rehabilitation session', pets[0]['name'], DEFAULT_CENTS))
```

`BEGIN IMMEDIATE` protects the check-and-insert sequence from concurrent writes. The connection context manager commits successful transactions and rolls back uncommitted changes when an exception occurs. The automatic demo bill is created on opening Payments, not directly by the Add Pet action, and only if the account has no existing bills. Adding a second pet does not automatically create a second bill. Set `DEFAULT_CENTS = 0` to disable automatic demo billing.

**Payment status workflow:**

```text
Unpaid ── customer submits Cash/GCash information ──> Pending
Pending ── customer changes payment information ───> Pending
Pending ── trusted operator confirms full receipt ──> Paid
```

The owner pays externally according to clinic instructions; PAWgress only records payment information. The operator independently verifies receipt and uses `Confirm received payment` to set the payment status to Paid and save `paid_at`. Pending bills remain included in the outstanding balance. Paid bills cannot be edited through the payment submission function.

### 4.6 Database Error Handling and Password Protection

| Situation | Implemented response |
|---|---|
| Account save fails | `Save failed` message; changes may remain in memory only |
| Invalid input or database exception in a pop-up form | `Check details` warning; pop-up remains open if the exception reaches `form()` |
| Payments cannot be loaded | `Unable to load payments` card with database error |
| Payment update matches no payable bill | `Bill is no longer payable.` |
| Invalid or already confirmed bill verification | `Cannot verify` error |
| SQLite constraint violation | Raised as a database exception and handled in applicable GUI workflows |

Parameterized SQL placeholders (`?`) separate user-entered values from SQL commands. Passwords are stored as salted hashes rather than plaintext:

```python
def digest(password, salt):
    return hashlib.pbkdf2_hmac(
        'sha256', password.encode(), bytes.fromhex(salt), 600000).hex()
```

Registration uses `secrets.token_hex(16)` to generate the salt. Sign-in compares hashes using `hmac.compare_digest()`. The database itself is not encrypted, and the billing mode does not require an operator password.

## 5. Tkinter GUI Design and Integration

### 5.1 Screen Layout

The interface uses a cream background, navy text and buttons, coral progress indicators, mint cards, and sand-colored secondary cards. It opens in a maximized window on supported platforms. The customer dashboard has a scrollable content area, a header with notes and alerts, and six navigation buttons.

```text
+------------------------------------------------------------------+
| PAWgress                                       [My notes][Alerts]|
+------------------------------------------------------------------+
| Active pet: [Pet name]                                           |
| [Switch / manage pets]                                           |
| Welcome, [Owner name]                                            |
| +--------------------------------------------------------------+ |
| | Pet recovery journey                                         | |
| | Therapy completion: 0%                                       | |
| | [Progress indicator]                                         | |
| +--------------------------------------------------------------+ |
| Therapy activities                    [Open therapy]             |
| Next appointment                      [Open schedule]            |
| [Add personal care note]                                         |
+------------------------------------------------------------------+
| Home    Therapy    Progress    Schedule    Payments    Profile  |
+------------------------------------------------------------------+
```

This is a text representation of the Home layout based on the source, not an actual screenshot.

| Screen | Purpose |
|---|---|
| Sign In / Create Account | Register or authenticate a pet owner |
| Home | Show the active pet, condition, therapy completion and next appointment |
| Therapy | View existing activities and mark or undo completion |
| Progress | Show activity completion and existing wellness history |
| Schedule | Show existing appointments in chronological order |
| Payments | Show outstanding balance, bills and Cash/GCash options |
| Profile | Edit owner name, manage multiple pets and log out |
| Local billing mode | List bills, create charges, inspect receipt information and confirm payment |

**Actual GUI screenshots — customer interface**

The following 24 screenshots were supplied by the student from a Windows demonstration dated December 15, 2026. They are shown in the supplied capture order and have not been altered. They were captured before the latest Python file was provided and illustrate the matching customer-facing interface. The local billing interface was not included in the supplied captures.

**Figure 1. Pet owner sign-in**

![Pet owner sign-in](screenshots/login.webp)

The maximized sign-in window provides email and password fields and a Create Account button.

**Figure 2. Account registration**

![Account registration](screenshots/create_account.webp)

The registration form collects the owner name, email, password, and password confirmation.

**Figure 3. Home before pet registration**

![Home before pet registration](screenshots/home_empty.webp)

The dashboard prompts the owner to add a first pet before tracking rehabilitation.

**Figure 4. Profile before pet registration**

![Profile before pet registration](screenshots/profile_empty.webp)

The signed-in profile displays the account information and an empty pet list.

**Figure 5. Add pet pop-up**

![Add pet pop-up](screenshots/add_pet.webp)

The form provides species selection, breed, separate years and months inputs, condition, and Save/Cancel actions.

**Figure 6. Completed pet registration form**

![Completed pet registration form](screenshots/add_pet_filled.webp)

The example form contains a five-month-old dog named Loki and an owner-entered condition.

**Figure 7. Home after pet registration**

![Home after pet registration](screenshots/home.webp)

Loki appears as the active pet; the dashboard displays the recorded condition, 0% therapy completion, and no upcoming appointment.

**Figure 8. Personal care note pop-up**

![Personal care note pop-up](screenshots/care_note.webp)

The owner can enter a personal observation through a separate form.

**Figure 9. Personal care note entry**

![Personal care note entry](screenshots/care_note_filled.webp)

The example observation is entered before saving; this screenshot does not establish that the note was saved.

**Figure 10. Therapy plan**

![Therapy plan](screenshots/therapy.webp)

The page shows 0% completion and explains that no prescribed activities have been recorded.

**Figure 11. Recovery progress**

![Recovery progress](screenshots/progress.webp)

The page shows therapy completion and an empty wellness history. The completion percentage is not a clinical recovery score.

**Figure 12. Appointment schedule**

![Appointment schedule](screenshots/schedule.webp)

The page displays the date and the absence of recorded appointments; owners must contact the clinic to book or reschedule.

**Figure 13. Payments and pending GCash bill**

![Payments and pending GCash bill](screenshots/payments.webp)

The account shows a ₱1,500.00 demonstration charge, a pending GCash status, and a reference. Pending bills remain included in the outstanding amount.

**Figure 14. Payment method selection**

![Payment method selection](screenshots/payment_method.webp)

The pop-up permits bill selection and offers Cash or GCash. It instructs users to pay externally and enter receipt information only.

**Figure 15. Cash payment information**

![Cash payment information](screenshots/cash_form.webp)

The cash form requests the payer name and provides Confirm and Cancel buttons.

**Figure 16. Cash payment information entered**

![Cash payment information entered](screenshots/cash_filled.webp)

An example payer name is supplied before confirmation.

**Figure 17. Payment saved confirmation**

![Payment saved confirmation](screenshots/pending_payment.webp)

The confirmation states that clinic confirmation is awaited, and the bill now shows Pending and Cash rather than Paid.

**Figure 18. GCash payment information**

![GCash payment information](screenshots/gcash_form.webp)

The form contains the sender name, last four digits of the mobile number, and transaction reference. This capture shows entered values, not a completed transfer.

**Figure 19. Profile with registered pet**

![Profile with registered pet](screenshots/profile.webp)

The profile displays Loki as active with species, breed, and age, along with Select pet, Edit, Remove, Add pet, and Log out controls.

**Figure 20. Edit account pop-up**

![Edit account pop-up](screenshots/edit_account.webp)

The name field is prefilled with the current owner name.

**Figure 21. Updated account name entry**

![Updated account name entry](screenshots/edit_account_filled.webp)

The example owner name is changed in the pop-up before saving.

**Figure 22. Updated owner profile**

![Updated owner profile](screenshots/account_updated.webp)

The changed owner name appears on the profile while the existing pet remains listed.

**Figure 23. Pet removal confirmation**

![Pet removal confirmation](screenshots/delete_confirmation.webp)

The application asks for confirmation before removal. This screenshot does not establish that deletion was completed.

**Figure 24. Edit pet pop-up**

![Edit pet pop-up](screenshots/edit_pet.webp)

The existing pet details are prefilled, allowing the owner to edit the pet information; a saved edit is not shown.

### 5.2 GUI Components

| Tkinter / ttk component | Purpose |
|---|---|
| `tk.Tk` | Main desktop application window |
| `tk.Frame` | Groups screens, cards, headers and navigation controls |
| `tk.Label` | Displays headings, text and numeric information |
| `tk.Entry` | Accepts text and password input |
| `tk.Button` | Triggers navigation, save, edit, delete and payment actions |
| `tk.StringVar` | Holds the current value of an input or selection |
| `ttk.Combobox` | Read-only selection of pet species, months, bill or customer email |
| `tk.Toplevel` | Creates pop-up forms and payment-selection windows |
| `tk.Canvas`, `ttk.Scrollbar` | Provides scrollable dashboard content |
| `ttk.Treeview` | Displays bills in a table in local billing mode |
| `messagebox` | Shows information, warnings, errors and confirmation dialogs |
| `pack()`, `grid()`, `place()` | Arranges widgets within their parent containers |

The reusable `bar()` function uses frames to draw horizontal progress indicators. The `label()`, `button()` and `card()` helpers maintain consistent styling throughout the interface.

### 5.3 Event Handling and Pop-ups

Unlike PyQt's signal-and-slot mechanism, Tkinter uses callback functions assigned to widget commands and event bindings. The reusable `button()` function connects each button to a supplied action:

```python
def button(parent, text, action, bg=NAVY):
    tk.Button(parent, text=text, command=action, bg=bg,
              fg=WHITE if bg == NAVY else NAVY, relief='flat',
              font=('Segoe UI', 10, 'bold'), cursor='hand2',
              pady=7, wraplength=700).pack(fill='x', pady=4)
```

The application also binds mouse-wheel scrolling and window resizing, and allows the Escape key to close a form. Pop-up forms use `grab_set()` to direct interaction to the current dialog until it is dismissed.

The inherited `BaseGUI.form()` method builds controls from the provided field list and invokes the supplied callback when the user saves:

```python
# Nested submit() callback inside BaseGUI.form()
def submit():
    try:
        action({k: v.get().strip() for k, v in values.items()})
    except (ValueError, sqlite3.Error) as e:
        messagebox.showwarning('Check details', str(e), parent=w)
        return
    if w.winfo_exists():
        w.destroy()
```

| Pop-up / message | Function |
|---|---|
| Add pet / Edit pet | Collect and validate pet profile information; years and months are separate inputs |
| Edit account | Update the owner's name |
| Add personal care note | Save a nonempty note with its date and author |
| Personal care notes | Show the active pet's notes or an empty-state message |
| Reminders | Show future recorded appointments and pending therapy activities |
| Confirm removal | Ask the owner before removing a pet and its nested information |
| Choose payment method | Select an outstanding bill and choose Cash or GCash |
| Cash payment information | Collect the payer name |
| GCash payment information | Collect sender name, last four mobile digits and transaction reference |
| Payment saved | Inform the customer that clinic confirmation is pending |
| Check details / Sign in failed | Explain invalid form input or authentication failure |
| Create bill / Payment information / Verify | Local billing forms, receipt details and manual payment confirmation |

If no outstanding bill exists, the payment-method window is a preview only and its detail form has no confirmation button. If no pet is registered, the Payments page instead asks the owner to add a pet first.

### 5.4 Integration Workflow

**Customer registration and sign-in**

1. Open PAWgress and choose Create Account.
2. Enter a full name, email address and matching passwords with at least eight characters.
3. The application performs a basic email-format check, rejects existing accounts and stores a salted password hash.
4. Return to sign-in and enter the registered credentials.
5. If authentication succeeds, the customer Home dashboard is displayed.

**Pet profile CRUD workflow**

1. Click **+ Add pet** from the welcome screen or Profile.
2. Enter a pet name, select Cat or Dog, and enter age in years and months. Breed and condition are optional.
3. `edit_pet()` validates the inputs. Years must be an integer from 0 to 100, and months must be from 0 to 11.
4. The new pet is appended to the account's pet list and becomes active. `save()` persists the account record.
5. Open Profile to view registered pets. Add a second pet to demonstrate multiple-pet support.
6. Use Select pet to switch the active pet, Edit to change its details, or Remove to delete it after confirmation.

**Therapy and progress workflow:** If a therapy plan has already been recorded, the owner can mark an activity completed or undo its completion. The application calculates completion as `round(100 * done / len(tasks))` when tasks exist, otherwise 0%. The percentage measures recorded activity completion, not clinical recovery.

**Customer payment workflow**

1. Register at least one pet and open Payments. The application creates the demo charge if eligible and displays the account's outstanding amount.
2. Click Pay Now and choose a bill and payment method.
3. Follow the clinic's external payment instructions and enter the requested receipt/payer information.
4. `choose_payment()` calls the selected payment object’s `validate()` method and updates the bill to Pending. The interface refreshes and displays an awaiting-confirmation message.
5. The local billing operator independently confirms receipt and marks the bill Paid. The customer can see the updated status when the page is reopened/refreshed.

## 6. Implemented System Functions

| Function / method | Responsibility | Layer |
|---|---|---|
| `connect()`, `init()` | Open database, enable foreign keys, create/migrate tables | Database |
| `load()`, `save_account()` | Retrieve and persist account JSON | Database |
| `bills()` | Retrieve payment rows, optionally filtered by email | Database |
| `demo_bill()` | Create the eligible account's first demo bill | Database / billing |
| `choose_payment()` | Validate receipt data and update bill to Pending | Database / validation |
| `digest()` | Hash password using PBKDF2-HMAC-SHA256 | Authentication utility |
| `ensure()`, `required()` | Reject failed conditions and empty required values | Validation utility |
| `PaymentMethod.__init__()`, `PaymentMethod.fields` | Store and expose immutable payment field definitions | OOP / validation |
| `PaymentMethod.validate()` | Define shared required-field and length rules | Abstract payment class |
| `CashPayment.validate()` | Apply shared Cash field validation | Payment subclass |
| `GCashPayment.validate()` | Apply shared validation and check four ASCII numeric digits | Payment subclass |
| `money()`, `age_parts()` | Format amounts and convert age to years/months | Utility |
| `label()`, `button()`, `bar()` | Create reusable GUI elements | GUI utility |
| `App.__init__()` | Initialize application, database and chosen interface | Application |
| `auth()`, `logout()` | Register/sign in and end the session | Authentication / GUI |
| `build_dashboard()`, `show()` | Construct layout and navigate between pages | GUI |
| `BaseGUI.form()`, `BaseGUI.card()` | Build reusable pop-ups and display cards | GUI base class |
| `save()` | Persist account changes and refresh page | GUI / database integration |
| `pet()`, `select()` | Access or switch the active pet | Application |
| `edit_pet()`, `remove()` | Add, edit and remove pet profiles | Application / CRUD |
| `edit_owner()`, `render_profile()` | Edit owner name and show account/pet information | GUI / CRUD |
| `render_home()` | Display the active pet's summary and next appointment | GUI |
| `render_therapy()`, `toggle()` | Display therapy and update activity completion | GUI / application |
| `render_progress()` | Display completion percentage and wellness history | GUI |
| `render_appointments()`, `alerts()` | Display existing schedule and reminders | GUI |
| `add_note()`, `notes()` | Add and view personal care notes | GUI / application |
| `render_payments()`, `pay()` | Display payment records and collect payment information | GUI / billing |
| `billing()` | Build the operator interface and its nested create, refresh, details and verification callbacks | GUI / billing |

## 7. Testing, Debugging, and Results

### 7.1 Test Environment

- Automated check environment: Linux, Python 3.13.5, SQLite 3.46.1, Tk 8.6.
- Database: an isolated temporary `database/pawgress.db` initialized from the supplied source; no existing user database was modified.
- Test method: Python compilation, direct database/function calls, and `App` method callbacks with the form/display and confirmation interactions substituted by test stubs.
- GUI startup check: the latest unmodified source successfully created, updated and closed its default customer window under Tk 8.6 with a virtual X display. This was a startup smoke test only, not a full GUI workflow test.
- Student demonstration environment: Windows desktop (Windows 11-style interface), December 15, 2026, as shown in the supplied screenshots. Exact Windows build and Python/Tk versions were not supplied.

### 7.2 Test Matrix

The following 18 checks were rerun using `PAWgress - python(4).py` in an isolated test environment. Callback tests exercise application logic and persistence, not visual rendering or real button interaction.

| Test ID | Feature / scenario | Input or precondition | Expected result | Observed result | Status |
|---|---|---|---|---|---|
| T01 | Initialize database | Fresh temporary directory; run initialization twice | Two application tables, no duplicate table error | `accounts` and `payments` created; no bills | Pass |
| T02 | Account persistence | Synthetic account and salted password digest | Account record saved and retrieved | Loaded record matched saved record | Pass (database) |
| T03 | No registered pet | Account has empty pet list | No demo bill | No bill returned | Pass |
| T04 | Add two pets | Milo, Dog; Luna, Cat | Both pets persisted; second pet active | Two pets saved; active index 1 | Pass (callbacks) |
| T05 | Invalid pet age | Age months = 12 | Reject invalid input | `ValueError` raised | Pass (callback) |
| T06 | Edit and select pet | Rename Milo and select first pet | Updated pet information persisted | Renamed pet retrieved from SQLite | Pass (callbacks) |
| T07 | Automatic demo charge | Account with pets; call demo billing twice | One Unpaid bill worth ₱1,500.00 | Exactly one matching bill | Pass |
| T08 | Invalid GCash digits | `12ab` as last four digits | Reject invalid input | `ValueError` raised | Pass |
| T09 | Cash submission | Valid payer name | Bill becomes Pending | Status Pending | Pass |
| T10 | Change payment option | Valid GCash name, digits `1234`, test reference | Update same pending bill | GCash method/reference stored; status Pending | Pass |
| T11 | Unauthorized bill update | Another account email | Reject update | `ValueError` raised | Pass |
| T12 | Add care note | Nonempty synthetic note | Persist note | Note retrieved from account JSON | Pass (callback) |
| T13 | Remove pet | Simulated positive deletion confirmation | Pet removed; active index valid; existing bills retained | One pet remained, active index 0; bill retained | Pass (callback) |
| T14 | Invalid payment account | Insert bill for nonexistent account | Reject foreign-key violation | `sqlite3.IntegrityError` raised | Pass |
| T15 | Class hierarchy and abstraction | Inspect inheritance and attempt `PaymentMethod([])` | Base class abstract; concrete subclasses and GUI inheritance present | Instantiation rejected with `TypeError`; hierarchy checks passed | Pass |
| T16 | Polymorphic validation | Invoke `validate()` on both objects in `METHODS` | Method-appropriate details returned | Cash payer and GCash digits returned correctly | Pass |
| T17 | Required and maximum-length checks | Blank payer; payer of 101 characters | Both invalid values rejected | `ValueError` raised for both | Pass |
| T18 | Encapsulated payment fields | Inspect tuple and attempt assigning `fields` | Immutable tuple exposed; no property setter | Tuple returned; assignment raised `AttributeError` | Pass |

The latest source also passed Python syntax compilation and a Linux virtual-display GUI startup smoke test.

**Manual GUI evidence and remaining tests:**

The screenshot evidence below is separate from the automated checks above. The captures were provided before the latest source file was supplied; they document the matching customer-facing screens, not a new Windows execution of version (4). A screenshot of a form or button establishes that it is displayed, not that every associated operation has been successfully tested.

| Test ID | Scenario | Observed evidence / result | Status |
|---|---|---|---|
| G01 | Launch on Windows | Maximized sign-in window displayed (Fig. 1). | Demonstrated |
| G02 | Registration and sign-in | Registration screen and signed-in dashboard/profile displayed (Figs. 2–4). The actual registration submission is not captured. | Partially demonstrated |
| G03 | Duplicate registration, short/mismatched password or invalid login | No warning/error capture supplied. | Not yet verified in GUI |
| G04 | Add, edit, select and remove pets | New pet appears in Home and Profile (Figs. 5–7, 19); edit form and removal confirmation shown (Figs. 23–24). Multiple-pet switching and completed edit/deletion are not captured. | Partially demonstrated |
| G05 | Payments before and after registering a pet | Account shows a ₱1,500.00 demo bill after registration (Fig. 13). Payment screen before registration is not captured. | Partially demonstrated |
| G06 | Invalid or incomplete GCash data | GCash input form shown (Fig. 18); no invalid-input warning captured. | Not yet verified in GUI |
| G07 | Confirm pending bill in local billing mode | No operator-side confirmation or Paid status captured. | Not yet verified in GUI |
| G08 | Reopen Payments after operator confirmation | No Paid bill or revised total captured. | Not yet verified in GUI |
| G09 | Therapy, Progress, Schedule and Alerts without clinical records | Therapy, Progress and Schedule display appropriate empty states (Figs. 10–12); Alerts pop-up is not captured. | Partially demonstrated |
| G10 | Toggle an existing therapy activity | No recorded activity is present in the screenshots. | Not yet verified in GUI |
| G11 | Restart and sign in to verify persistence | No restart sequence captured. | Not yet verified in GUI |
| G12 | Enter personal care note | Form and entered observation shown (Figs. 8–9); saved-note display not captured. | Partially demonstrated |
| G13 | Submit Cash receipt information | Payment saved message, Pending status and Cash method shown (Figs. 15–17). The amount remains due until clinic confirmation. | Demonstrated |
| G14 | View GCash receipt form and recorded pending bill | GCash fields and a pending GCash bill with a reference are visible (Figs. 13, 18); no real transfer is established. | Pending record demonstrated |
| G15 | Edit owner name | Original name, edited input and updated profile shown (Figs. 20–22). | Demonstrated |

**Additional evidence recommended:** invalid login/registration, invalid pet age, multiple-pet switching, saved pet edit and completed removal, saved note display, no-pet Payments, invalid GCash digits, Alerts, therapy completion with existing activities, restart persistence, and local billing verification with Paid status. No screenshots for these unobserved outcomes have been fabricated.

### 7.3 Debugging Narrative

**Platform compatibility — implemented change:** The earlier source used `self.root.state('zoomed')` on all platforms, which failed in a previous Linux/X11 startup check. The latest source chooses the window configuration according to `sys.platform`: Windows uses `state('zoomed')`, Linux uses `attributes('-zoomed', True)`, and other platforms use `geometry('1000x750')`.

**Verification:** The latest unmodified source passed a startup smoke test under a Linux virtual X display. The previously supplied Windows screenshots show the maximized customer interface. Full manual workflow testing and testing on other operating systems remain outstanding.

**Payment validation — implemented refactoring:** The latest source moves payment-specific field definitions and validation into `PaymentMethod`, `CashPayment` and `GCashPayment`. Direct tests confirmed that the abstract class cannot be instantiated, both concrete implementations validate valid data, and blank or overlength inputs and invalid GCash digits are rejected. No payment transfer was performed.

**Additional code-review finding:** `save()` catches SQLite errors internally and returns without re-raising. Consequently, a caller using `form()` may close the form after a failed save, even though a Save failed message was displayed. A future improvement is to propagate the error or return a success flag so the form only closes when persistence succeeds. This scenario was identified by reading the code, not by forcing a save failure in the GUI.

## 8. Conclusion and Limitations

PAWgress demonstrates the integration of Python application logic, object-oriented design through `PaymentMethod`, `CashPayment`, `GCashPayment`, `BaseGUI`, and `App`, demonstrating encapsulation, inheritance, polymorphism and abstraction, a Tkinter desktop interface, and persistent SQLite storage. Its customer-centered design provides pet owners with a single place to manage pet profiles, view recorded rehabilitation information, record personal care notes, and submit payment information. Full application-level CRUD is implemented for pet profiles. Payment records support creation, retrieval and status updates, with manual verification by a local billing operator.

The 18 automated checks on the latest source confirmed the OOP structure and payment validation, database initialization, account persistence, multiple-pet creation, profile editing and deletion, selected input validation, and payment-information updates. The supplied Windows screenshots document the customer interface, pet registration, empty clinical pages, account-name editing and pending payment submission. Additional GUI tests listed in Section 7.2 are still needed to establish complete end-to-end functionality.

**Current limitations and future enhancements:**

- **Customer-view scope:** PAWgress is intentionally designed primarily from the customer's (pet owner's) perspective. Its main interface prioritizes accessibility, ease of use, and convenience for owners monitoring their pets' rehabilitation journey. It is not a complete veterinary clinic management system.
- **No dedicated clinical or administrator interface:** Veterinarians and clinic staff do not have a complete interface for managing clinical records, prescribing treatments, or scheduling appointments. The separate local billing utility is limited to bill creation, receipt review, and manual payment confirmation; it is not a full administrator dashboard.
- **Limited clinical interaction:** Customers can view recorded therapy plans, wellness records, and appointments, mark existing therapy activities as completed, and add personal care notes. They cannot prescribe or modify treatment plans, enter wellness measurements, or book and reschedule appointments directly through the current application. These clinical management functions may be added in a future version.
- The OOP model focuses on payment validation and GUI reuse. Pet and account records are still dictionaries, and database operations remain module-level functions rather than dedicated repository classes.
- Cash and GCash are receipt-information options only. No actual payment gateway, external transaction verification API or automated money transfer is integrated.
- The separate `--billing` mode is intended for a trusted local operator and has no independent authentication or role-based access control. The database is not encrypted.
- Account and pet information is stored as JSON in the `accounts` table. A normalized relational schema with unique pet IDs would improve data integrity and filtering. Removing or renaming a pet does not remove or rename existing payment references.
- Payment lists and balances are account-wide, not filtered by active pet. A demo bill is generated once for an eligible account, not for every new pet.
- No account or payment deletion feature, password recovery, external notifications, cloud synchronization, or full clinic administration is implemented.
- The local account JSON is overwritten on save; robust concurrent editing and conflict detection are not implemented.
- The latest code selects a platform-dependent window configuration. Linux startup passed in a virtual display; the supplied Windows screenshots document the earlier demonstration. Full workflow and cross-platform testing remain incomplete.

## 9. References

Relevant official documentation for the libraries used in the submitted source (for further reading; original development references were not supplied):

- Python Software Foundation. *Python documentation*. https://docs.python.org/3/
- Python Software Foundation. *tkinter — Python interface to Tcl/Tk*. https://docs.python.org/3/library/tkinter.html
- Python Software Foundation. *tkinter.ttk — Tk themed widgets*. https://docs.python.org/3/library/tkinter.ttk.html
- Python Software Foundation. *sqlite3 — DB-API 2.0 interface for SQLite databases*. https://docs.python.org/3/library/sqlite3.html
- Python Software Foundation. *hashlib — Secure hashes and message digests*. https://docs.python.org/3/library/hashlib.html
- Python Software Foundation. *abc — Abstract Base Classes*. https://docs.python.org/3/library/abc.html
- Python Software Foundation. *json — JSON encoder and decoder*. https://docs.python.org/3/library/json.html
- SQLite. *SQLite foreign key support*. https://www.sqlite.org/foreignkeys.html

## Appendix A. Project Layout

```text
PAWgress/
├── PAWgress - python(4).py     # Submitted application source
├── README.md                  # Technical documentation
├── database/                  # Automatically created at runtime
│   └── pawgress.db             # SQLite database
└── screenshots/               # 24 supplied GUI captures referenced by README.md
```

The application creates the database automatically. The documentation package includes the latest Python source and the `screenshots/` folder containing the 24 supplied GUI captures. Keep it beside `README.md` so the relative image links render correctly.

## Appendix B. Installation and Running the Application

### Requirements

- Python 3 with Tkinter and SQLite support (the source imports only standard-library modules).
- A graphical desktop environment with Tk installed. The latest source selects window sizing based on the operating system; full cross-platform workflow testing is still required.
- Write permission in the directory containing the Python file, so the application can create its local database.

### Run the customer interface

Open a terminal or Command Prompt in the project folder and execute:

```bash
python "PAWgress - python(4).py"
```

On Windows, `py "PAWgress - python(4).py"` can also be used if the Python launcher is installed. Create a new account on first use, sign in and register a pet.

### Run the local billing interface

For trusted local demonstration only:

```bash
python "PAWgress - python(4).py" --billing
```

The operator interface accesses the same SQLite database if launched from the same source location. Only confirm receipt after independently verifying the full payment. Use synthetic information during testing, not real financial details.

### Check Tkinter installation

```bash
python -m tkinter
```

No third-party `pip` package, database server or separate SQL import is required for the submitted implementation. Keep the database file when restarting the program to retain saved records. Back it up before making schema changes or replacing it.

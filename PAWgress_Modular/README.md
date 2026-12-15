# PAWgress — Pet Rehabilitation Management System

Modular Python/Tkinter edition, reorganized from `PAWgress - python(5).py`. The customer interface, layout, labels, colors, business rules, payment classes and SQLite schema are retained. Each feature now lives in its own package. This is a local desktop application primarily designed for pet owners; the billing utility is a separate trusted-operator mode.

## Run on Windows

1. Extract the entire ZIP, not just `main.py`.
2. Install Python 3 with Tkinter and SQLite support (standard library). No pip installation is required.
3. Double-click **Run PAWgress.bat** for the customer interface.
4. Double-click **Run Billing.bat** for the local billing utility.

Both launchers check for Python and run the same `main.py`. In PyCharm, open the `PAWgress_Modular` folder as a project, select a Python 3 interpreter and run `main.py`. Use `--billing` as a script argument for billing mode.

Alternatively, in a terminal opened in this folder:

```sh
python main.py
python main.py --billing
```

## Project structure

```text
PAWgress_Modular/
├── database/
│   ├── __init__.py
│   ├── storage.py
│   └── pawgress.db          # created automatically on first run
├── features/
│   ├── accounts/            # profile, owner editing and account persistence
│   ├── appointments/        # appointment schedule
│   ├── authentication/     # registration, login and logout
│   ├── billing/            # operator bill creation and confirmation
│   ├── dashboard/          # page navigation and dashboard layout
│   ├── home/               # active pet and recovery summary
│   ├── notifications/      # appointment and therapy reminders
│   ├── payments/           # customer payments and OOP payment methods
│   ├── pets/               # pet profile CRUD and selection
│   ├── progress/           # therapy completion and wellness history
│   ├── records/            # personal care notes
│   ├── therapy/            # existing therapy activities and completion
│   ├── __init__.py
│   ├── common.py           # BaseGUI, forms, cards and shared widgets
│   ├── theme.py            # original color palette
│   └── validation.py       # shared input validation and password hashing
├── main.py                 # App class and entry point
├── README.md
├── Run PAWgress.bat
└── Run Billing.bat
```

Every feature package contains `__init__.py` and `view.py`. The payments package also has `methods.py`.

## Features retained

- Account registration, password validation, sign-in and logout.
- Pet creation, viewing, updating, removal with confirmation, multiple-pet selection, and age in years and months.
- Owner name editing, dashboard, therapy progress and activity completion, existing appointment and wellness history, reminders and personal care notes.
- Automatic demonstration bill (PHP 1,500, once per eligible account), account-wide outstanding balances, Cash/GCash receipt submission and Pending status, and payment history.
- Local billing mode for creating bills, reviewing payment information, refreshing the list and confirming received payments.
- Original GUI design, pop-up forms and validation/error messages.

## Object-oriented programming

`features/payments/methods.py` retains the original `PaymentMethod` abstract base class, private `__fields` tuple, read-only `fields` property, `CashPayment` and `GCashPayment` subclasses, and their overridden `validate()` methods. The selected payment object validates input polymorphically. `features/common.py` retains `BaseGUI` with the original reusable `form()` and `card()` methods. The `App` class in `main.py` inherits `BaseGUI` and the feature mixins, giving it access to the original application methods across modules.

## Database

`database/storage.py` initializes the original `accounts` and `payments` tables. The `accounts` table stores account and pet JSON data; `payments` records bills and payment states. The database is shared by both launch modes. If you want to retain data from the previous PAWgress version, close both applications, back up your existing `pawgress.db`, and copy it into this project's `database/` folder before running. No existing personal database is bundled in this ZIP.

## Scope and limitations

The refactor does not add or remove clinical functionality: therapy, wellness and appointment records are displayed when already available; there is no clinical data-entry interface. Pet profiles have application-level CRUD, but account and payment rows cannot be deleted through the GUI. Payment receipt recording is not a payment gateway. The local billing mode does not authenticate the operator; use it only in a trusted local demonstration. The original known limitations, including handling of failed account saves, are unchanged.

## Verification

All 23 original `App` methods were moved into modules or kept in `main.py`; method bodies were preserved, with formatting expanded for readability. The database path was adjusted to resolve from the new `database` package. All Python modules compiled. An isolated Linux virtual-display test exercised registration/login, adding/editing/removing pets, profile editing, personal care notes, rendering clinical pages with sample data, therapy completion, demo billing, Cash/GCash submission, invalid GCash validation, operator confirmation, bill creation and restart persistence. Native Windows batch execution and visual pixel-by-pixel comparison were not performed. The project now spans multiple files and exceeds 200 lines in total, although individual modules are below 200 lines.

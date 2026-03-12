# National E-Voting System – Refactored

# Group members
- Amanya Sisulu Tumushabe M24B23/006
- Mugoya Andrew M24B23/013 b27507
- Ahumuza Williams Ashaba S24B23/009 B29660
- Kizito Newton Ssekankya S24B23/110 B30749


## Project Structure

```
evoting/
├── main.py                  
│
├── models/
│   └── models.py            
│                           
│
├── data/
│   └── store.py            
|
├── services/
│   └── services.py          # All business logic & validation
│                            
├── ui/
│   ├── login_ui.py          # Login screen & voter self-registration
│   ├── admin_ui.py          # All 32 admin menu options
│   └── voter_ui.py          # Voter dashboard 
│
└── utils/
    ├── console.py           
    └── security.py          
```


## Design Decisions

### 1 — Modular Design

The monolith was one 1 632-line file with no modules.  It has been split into
**seven focused modules**, each with a single clear responsibility:

| Module | Responsibility |
|---|---|
| `utils/console.py` | Terminal colours and display helpers only |
| `utils/security.py` | Cryptographic utilities only |
| `models/models.py` | Data-carrier classes – no I/O, no logic |
| `data/store.py` | State ownership and JSON persistence |
| `services/services.py` | All validation and mutation (business logic) |
| `ui/admin_ui.py` | Admin console screens |
| `ui/voter_ui.py` | Voter console screens |
| `ui/login_ui.py` | Login / registration screen |

### 2 — Object-Oriented Design

The original code stored everything as raw dicts and modified them directly
everywhere.  The refactor introduces six **model classes** (`Candidate`,
`VotingStation`, `Position`, `Poll`, `Voter`, `Admin`) that:

- encapsulate their underlying dict 
- expose typed `@property` accessors so callers never touch raw keys
- expose mutation methods (`deactivate()`, `verify()`, `update()`, etc.)
  that enforce valid state changes
- include a static `create()` factory method for consistent construction


### 3 — Separation of Concerns

Three distinct layers, with strict one-way dependency:


UI  →  Services  →  Models / Store


- **UI layer** (`ui/`) only calls service methods and console helpers.
  It contains zero business logic and never accesses `store` directly
  except to read collections for display iteration.
- **Service layer** (`services/`) contains all validation, eligibility
  checks, state transitions, and audit logging.  It never imports
  anything from the UI.
- **Data layer** (`data/store.py` + `models/`) owns state and
  persistence.  It has no knowledge of either UI or services.
- **Utilities** (`utils/`) are stateless helpers with no dependencies
  on any other application layer.

### 4 — Clean Code

| Problem in monolith | Fix applied |
|---|---|
| 1 632 lines in one file | Split across 8 focused modules |
| Global mutable variables everywhere | Single `DataStore` singleton |
| Inline validation mixed with display code | Validation moved to services; raises `ValueError` |
| Repeated `if not x: error(); pause(); return` patterns | Services raise, UI catches in one place |
| Raw dict access (`c["full_name"]`) throughout | Typed properties on model objects |
| Magic strings for dict keys | Properties with meaningful names |
| God functions (e.g. `cast_vote` doing auth + logic + display) | Each function does one thing |
| Inconsistent naming | PEP 8 throughout; verb-noun method names |


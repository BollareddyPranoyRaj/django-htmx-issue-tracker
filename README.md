# Progressively Enhanced Issue Tracker with Django and HTMX

A server-rendered Kanban board and issue tracker built with **Django**, **PostgreSQL**, and **Docker**, progressively enhanced using **HTMX** (or vanilla JS) for a dynamic, Single-Page-Application (SPA) user experience.

This project demonstrates the principles of **Progressive Enhancement**: the entire application is fully functional using standard browser-native HTML/CSS (forms and redirects) when JavaScript is completely disabled, and becomes a dynamic, live-updating SPA when JavaScript and HTMX are enabled.

---

## Technical Stack & Architecture

- **Backend**: Django 5.0 (Python 3.11)
- **Database**: PostgreSQL 15
- **Enhancement**: HTMX 1.9 (layered on top of Django forms and views)
- **Styling**: Tailwind CSS
- **Containerization**: Docker & Docker Compose
- **Web Server**: Gunicorn

### Progressive Enhancement Flow

```
                      +-----------------------------+
                      |       User's Browser        |
                      +--------------+--------------+
                                     |
                                     | (Clicks status change or submits comment)
                                     v
                       +-------------+-------------+
                       |        Django View        |
                       +-------------+-------------+
                                     |
                         Is "HX-Request" present?
                                     |
                  +------------------+------------------+
                  | No                                  | Yes
                  v                                     v
       +----------+-----------+             +-----------+-----------+
       |   Standard Request   |             |   HTMX-Enhanced Res   |
       |  (Redirects/Full page|             |   (HTML fragment)     |
       +----------+-----------+             +-----------+-----------+
                  |                                     |
                  v                                     v
       Browser reloads page                  HTMX swaps element in DOM
```

1. **No-JS Base Layer**: When JS is disabled, issue status changes and comment creation submit standard POST requests which update the database and return a `302 Redirect` back to the board or detail page.
2. **Enhanced JS/HTMX Layer**: When JS is enabled, HTMX intercepts the request and appends a `HX-Request: true` header. The Django view detects this and renders a partial template (e.g., `_issue_card.html` or `_comment.html`) returning it with a `200 OK`. HTMX swaps the new fragment into the page DOM without reloading.
3. **Dynamic Kanban Column Sorting**: A lightweight JS event listener on the frontend intercepts the HTMX swap, reads the card's updated status from a data attribute, and physically moves the updated card to the correct Kanban column (To Do, In Progress, Done) in the DOM, keeping the board counts updated.

---

## Database Schema

The database structure is built inside PostgreSQL with three primary tables:

1. **`tracker_project`**: Represents a software project.
   - `id` (BigInt, Primary Key)
   - `name` (Varchar 255)
   - `description` (Text)
2. **`tracker_issue`**: Represents a task, feature, or bug within a project.
   - `id` (BigInt, Primary Key)
   - `title` (Varchar 255)
   - `description` (Text)
   - `status` (Varchar 50, choices: `'To Do'`, `'In Progress'`, `'Done'`)
   - `project_id` (ForeignKey to `tracker_project`)
   - `created_at` (DateTimeField)
   - `updated_at` (DateTimeField)
3. **`tracker_comment`**: Represents a discussion comment on an issue.
   - `id` (BigInt, Primary Key)
   - `content` (Text)
   - `issue_id` (ForeignKey to `tracker_issue`)
   - `created_at` (DateTimeField)

---

## Getting Started & Installation

### Prerequisites

- [Docker](https://docs.docker.com/get-docker/)
- [Docker Compose](https://docs.docker.com/compose/install/)

### Running the Application

1. **Clone the Repository**:
   Clone the repo and navigate to the project directory.

2. **Initialize Environmental Variables**:
   Copy `.env.example` into a local `.env` file:
   ```bash
   cp .env.example .env
   ```

3. **Start Docker Compose**:
   Run the following command to build the Docker image, download PostgreSQL, and spin up both containers:
   ```bash
   docker compose up --build -d
   ```

4. **Verify Database Seeding & Startup**:
   - The startup script `entrypoint.sh` automatically waits for the PostgreSQL database to become online.
   - It runs Django database migrations.
   - It runs the custom seeding command `python manage.py seed_data` to automatically create 3 projects, multiple issues, and initial comments.
   - Gunicorn starts and runs the web app.

5. **Access the App**:
   Open your browser and navigate to:
   - Project List / Home: `http://localhost:8000/`
   - Test Board: `http://localhost:8000/projects/1/`

---

## Running the Tests

The codebase includes a thorough unit test suite validating all GET/POST requests in both standard browser redirects and HTMX partial request modes.

To execute tests inside the running Docker container:
```bash
docker compose exec web python manage.py test tracker
```

Output:
```text
Creating test database for alias 'default'...
Found 8 test(s).
System check identified no issues (0 silenced).
........
----------------------------------------------------------------------
Ran 8 tests in 0.035s

OK
Destroying test database for alias 'default'...
```

---

## Folder Structure

```text
├── Dockerfile                  # Django container specification
├── README.md                   # Project documentation
├── docker-compose.yml          # Postgres + Gunicorn services orchestrator
├── entrypoint.sh               # Runs db-check, migrations, seeding, & server
├── requirements.txt            # Python dependencies
├── .env.example                # Sample environment configurations
├── .env                        # Local development env secrets
├── manage.py                   # Django CLI tool
├── issue_tracker/              # Main project configurations directory
│   ├── settings.py             # Project configurations (uses django-dotenv)
│   ├── urls.py                 # Root URL configuration
│   └── ...
└── tracker/                    # Core issue tracker app
    ├── models.py               # Project, Issue, Comment model definitions
    ├── views.py                # Handles redirects vs HTMX fragment rendering
    ├── urls.py                 # Route definitions for board actions
    ├── forms.py                # Issue and Comment ModelForms
    ├── migrations/             # Database migrations
    ├── management/             # Custom seed command module
    ├── tests/                  # Unit test suite verifying both request modes
    └── templates/              # HTML Templates (Kanban, details, partials)
```

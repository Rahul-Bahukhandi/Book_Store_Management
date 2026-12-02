# Book Store Management – Flask Web Application

## Architecture
- `app.py`: application factory and Blueprint registration only.
- `routes/`: HTTP routes, form validation, template rendering and redirects.
- `queries/`: SQL grouped by database table.
- `database.py`: PostgreSQL connection for the Flask application.
- `utils/`: login decorator and toast messages.
- `templates/` and `static/`: existing frontend assets retained.

## Query modules (one per table)
| Table | Query module |
|---|---|
| admins | `queries/admin_queries.py` |
| books | `queries/book_queries.py` |
| customers | `queries/customer_queries.py` |
| sales | `queries/sale_queries.py` |
| sale_items | `queries/sale_item_queries.py` |
| book_rentals | `queries/rental_queries.py` |

The uploaded application uses the SQL table names `sales` and `book_rentals`.
If your live database instead uses `sale` or `book_rental`, update the SQL
identifiers consistently after confirming the actual schema.

## Run the Flask app
Open a terminal in this `web_app` directory, activate your existing Python
environment (or create a new one), install requirements, set the environment
variables shown in `.env.example`, and run:

```bash
pip install -r requirements.txt
python app.py
```

`python-dotenv` is optional; environment variables can also be set in the
terminal or IDE run configuration. Never commit your real database password
or production SECRET_KEY.

The terminal-based application at the project root is retained separately.
Its root `database.py` was not changed.

# Contributing

Thanks for your interest in **Vente Terrains**!

## Workflow

1. Fork the repository and create a branch from `main`:
   `git checkout -b feature/short-description`
2. Set up the project (see the [README](README.md#getting-started)).
3. Make your change. Keep commits small and focused.
4. Run the checks locally:
   ```bash
   cd vente_terrains
   python manage.py check
   python manage.py makemigrations --check --dry-run
   python manage.py test
   ```
5. If you changed a model, commit the generated migration file too.
6. Open a Pull Request describing **what** changed and **why**.

## Commit messages

Use short, imperative messages, e.g. `Add price filter to terrain list`,
`Fix notification fields in reservation view`.

## Code style

- Follow PEP 8 for Python; 4-space indentation.
- Keep templates in `gestion/templates/` and reusable blocks in `components/`.
- Never commit secrets, `.env` files, databases or uploaded media.

## Reporting bugs

Open an issue with the steps to reproduce, what you expected, and what happened
(include the traceback if there is one).

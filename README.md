[![Review Assignment Due Date](https://classroom.github.com/assets/deadline-readme-button-22041afd0340ce965d47ae6ef1cefeee28c7c493a6346c4f15d667ab976d596c.svg)](https://classroom.github.com/a/pojc9C69)

**Project Name:** Predictive truck maintainance
**Status:** [Draft]  
**Last Updated:** 04/09/2025
**Authors:** Nils Vos, Ibrahim Abdo, Maria Salop, Sasha Stacie, Lotte van der Veer
**Collaborators:** Nils Vos, Ibrahim Abdo, Maria Salop, Sasha Stacie, Lotte van der Veer

## Sign-off Grid

| Team Member | Role | Date |
| ----------- | ---- | ---- |
| Ibrahim Abdo | Data Scientist | 04/09/2025 |
| Maria Salop | Data Engineer | 04/09/2025 |
| Sasha Stacie | Data Scientist | 04/09/2025 |
| Lotte van der Veer | Analytics Translator | 04/09/2025 |
| Nils Vos | Data Engineer | 04/09/2025 |

# DAF Predictive Maintenance

Predictive maintenance system for DAF trucks at Van Tilburg-Bastianen.

## Setup

1. Install Poetry: `curl -sSL https://install.python-poetry.org | python3 -`
2. Install dependencies: `poetry install`
3. Activate environment: `poetry shell`

## Development

- Run tests: `poetry run pytest`
- Format code: `poetry run black src/`
- Start Jupyter: `poetry run jupyter lab`

## Project Structure

- `src/daf_pm/`: Main package code
- `notebooks/`: Jupyter notebooks for exploration
- `tests/`: Test files
- `data/`: Data storage (not in git)
- `configs/`: Configuration files
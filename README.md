# AdNabu QA Engineer Assignment

Automated test for the AdNabu Test Store — searches for a product and adds it to the cart.

---

## Project Structure

```
adnabu_qa/
    tests/
       conftest.py
       test_search_and_add_to_cart.py   # Main test file
    requirements.txt
    README.md


## Pre requisites

Tool and Version
Python | 3.8
Google Chrome | Latest stable 
pip | Latest 



## Setup

```bash
# 1. Clone the repo
git clone https://github.com/<your-username>/adnabu-qa-assignment.git
cd adnabu-qa-assignment


# 3. Install dependencies
pip install -r requirements.txt
```

---

## Running the Tests

### Run all tests

### Run with HTML report
```bash
pytest tests/ -v --html=reports/report.html --self-contained-html
```


---

## Configuration

All configurable values are at the top of `tests/test_search_and_add_to_cart.py`:
| `STORE_URL` | `https://adnabu-store-assignment1.myshopify.com` | Store URL |
| `STORE_PASSWORD` | `AdNabuQA` | Password gate key |
| `SEARCH_TERM` | `shirt` | Product keyword to search |
| `TIMEOUT` | `15` | Explicit wait timeout (seconds) |



## Test Report

After running with `--html`, open `reports/report.html` in any browser to see the full report with pass/fail status, durations, and any captured logs.


## Submission

Email: hr@adnabu.com  
Include: GitHub repo link + this README + generated HTML report.

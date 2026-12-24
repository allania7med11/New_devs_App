back:
	cd backend && uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

front:
	cd frontend && npm run dev

pre-commit:
	cd backend && uv add --dev pre-commit
	uv run pre-commit install --install-hooks --overwrite

uv-install:
	cd backend && uv sync

# Demo for the cents bug: one 1.005 booking on Client A's prop-003 (Country Villa Estate) in January 2024, a month with no other bookings
PSQL = docker compose exec db psql -U postgres -d propertyflow -c

demo-rounding-add:
	$(PSQL) "INSERT INTO reservations (id, property_id, tenant_id, check_in_date, check_out_date, total_amount) VALUES ('res-demo-rounding', 'prop-003', 'tenant-a', '2024-01-10 12:00+00', '2024-01-12 12:00+00', 1.005);"
	docker compose exec redis redis-cli FLUSHALL

demo-rounding-remove:
	$(PSQL) "DELETE FROM reservations WHERE id = 'res-demo-rounding';"
	docker compose exec redis redis-cli FLUSHALL

test:
	docker compose exec backend python -m pytest -v

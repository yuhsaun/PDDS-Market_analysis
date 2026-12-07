# Database: `supermarket_2025.db`

SQLite database of supermarket sales in the UK. All amounts are in British pounds (£).
Transactions run from 2025-01-01 to 2025-12-31.

## Tables

| Table | Rows | Description |
|---|---|---|
| `Customer` | 200 | One row per registered customer |
| `Product` | 28 | One row per product |
| `Transaction` | 1,215 | One row per shopping trip (basket) |
| `TransactionItem` | 3,938 | One row per product line in a transaction |

### Customer
- `customer_id` (primary key)
- `first_name`, `last_name`, `email`, `phone_number`

### Product
- `product_id` (primary key)
- `product_name`
- `category` (Home Decor, or Gifts & Accessories)
- `current_price` (£)
- `stock_quantity`

### Transaction
- `transaction_id` (primary key)
- `transaction_date` (text, YYYY-MM-DD)
- `transaction_time` (text, HH:MM:SS)
- `customer_id` (foreign key to `Customer`)

### TransactionItem
- `transaction_id` (foreign key to `Transaction`) and `line_no`, together the primary key
- `product_id` (foreign key to `Product`)
- `quantity`
- `purchase_price` (£ per unit at the time of purchase)

## Relationships
`Customer` 1 - many `Transaction` 1 - many `TransactionItem` many - 1 `Product`

## How the dashboard uses it
- **Revenue** = `quantity * purchase_price`, summed per product and month (Tina)
- **Customer total spend** = revenue summed per customer (Ning)
- **Product pairs** = two products in the same transaction, counted by distinct `transaction_id` (Amelia)

## Notes
- Triggers (`enforce_2025_insert`, `enforce_2025_update`) only allow transactions dated in 2025.
- 197 of the 200 customers made at least one purchase.

# DesiMeal CRM — Database Schema Context

## 1. Database Overview

This database manages a tiffin delivery business, including:
- Customer management and delivery areas.
- Daily meal orders and delivery tracking.
- Customer payments and outstanding balances.
- Customer deposits and meal deposit applications.
- Daily business expenses.
- Recurring orders and skipped deliveries.
- Application users and permissions.

Database: PostgreSQL (Supabase)  
Schema: `public`

## 2. Tables and Columns

### 2.1 Customer Management

#### Table: `customers`
Stores customer profiles and their default meal preferences.

| Column | Type | Nullable | Description |
|---|---|---|---|
| id | uuid | NO | Customer ID; primary key |
| name | text | NO | Customer name |
| phone | text | YES | Phone number |
| address | text | YES | Delivery address |
| default_tiffin_count | integer | YES | Default number of tiffins |
| cost_per_tiffin | numeric | YES | Price per tiffin |
| created_at | timestamptz | YES | Creation timestamp |
| comments | text | YES | Customer comments |
| recurring_days | ARRAY | NO | Days of recurring orders |
| area_id | bigint | YES | Delivery area reference |

#### Table: `customer_areas`
Stores delivery areas.

| Column | Type | Nullable | Description |
|---|---|---|---|
| id | bigint | NO | Area ID; primary key |
| name | text | NO | Area name |
| is_active | boolean | NO | Whether area is active |
| created_at | timestamptz | NO | Creation timestamp |

#### Table: `customer_account_settings`
Stores customer-specific account configuration.

| Column | Type | Nullable | Description |
|---|---|---|---|
| customer_id | uuid | NO | Customer reference; primary key candidate |
| start_date | date | NO | Account start date |
| created_at | timestamptz | NO | Creation timestamp |
| updated_at | timestamptz | NO | Last update timestamp |

### 2.2 Orders and Delivery

#### Table: `daily_orders`
Stores individual customer meal orders for specific dates.

| Column | Type | Nullable | Description |
|---|---|---|---|
| id | uuid | NO | Order ID; primary key |
| customer_id | uuid | YES | Customer reference |
| order_date | date | YES | Order date |
| tiffin_count | integer | NO | Number of tiffins |
| is_delivered | boolean | YES | Delivery status |
| is_paid | boolean | YES | Payment status |
| payment_amount | numeric | YES | Payment amount |
| notes | text | YES | Order notes |
| created_at | timestamptz | YES | Creation timestamp |
| comments | text | YES | Additional comments |
| total_amount | numeric | YES | Total order amount |
| delivery_sequence | integer | YES | Delivery sequence |
| meal_type | text | YES | Meal type |
| amount_paid | numeric | YES | Amount paid |
| payment_notes | text | YES | Payment notes |
| receipt_printed_at | timestamptz | YES | Receipt print timestamp |
| is_auto_generated | boolean | NO | Whether order was auto-generated |
| payment_reference | text | NO | Payment reference |
| delivery_agent_email | text | YES | Assigned delivery agent |
| receipt_amount | numeric | YES | Amount recorded on receipt |
| receipt_print_skipped_at | timestamptz | YES | Receipt skip timestamp |

#### Table: `recurring_order_skips`
Stores dates on which a customer's recurring order is skipped.

| Column | Type | Nullable | Description |
|---|---|---|---|
| customer_id | uuid | NO | Customer reference |
| order_date | date | NO | Skipped order date |
| created_at | timestamptz | NO | Creation timestamp |

### 2.3 Payments and Deposits

#### Table: `payment_logs`
Stores payment transactions associated with orders.

| Column | Type | Nullable | Description |
|---|---|---|---|
| id | uuid | NO | Payment log ID; primary key |
| order_id | uuid | NO | Order reference |
| amount | numeric | NO | Payment amount |
| payment_date | timestamp | NO | Payment timestamp |
| notes | text | YES | Payment notes |
| created_at | timestamp | YES | Creation timestamp |

#### Table: `customer_deposits`
Stores advance deposits made by customers.

| Column | Type | Nullable | Description |
|---|---|---|---|
| id | bigint | NO | Deposit ID; primary key |
| customer_id | uuid | NO | Customer reference |
| deposit_date | date | NO | Deposit date |
| amount | numeric | NO | Original deposit amount |
| remaining_amount | numeric | NO | Unused deposit balance |
| notes | text | YES | Deposit notes |
| created_at | timestamptz | NO | Creation timestamp |

#### Table: `customer_deposit_allocations`
Tracks how customer deposits are allocated to individual orders.

| Column | Type | Nullable | Description |
|---|---|---|---|
| id | bigint | NO | Allocation ID; primary key |
| deposit_id | bigint | NO | Deposit reference |
| daily_order_id | uuid | NO | Order reference |
| amount | numeric | NO | Allocated deposit amount |
| created_at | timestamptz | NO | Creation timestamp |

#### Table: `customer_meal_deposit_applications`
Stores customer deposit applications against meal dates and types.

| Column | Type | Nullable | Description |
|---|---|---|---|
| customer_id | uuid | NO | Customer reference |
| order_date | date | NO | Meal order date |
| meal_type | text | NO | Meal type |
| applied_amount | numeric | NO | Applied deposit amount |
| delivery_claimed | boolean | NO | Whether delivery was claimed |
| created_at | timestamptz | NO | Creation timestamp |

### 2.4 Business Expenses

#### Table: `daily_expenses`
Stores daily business expenses.

| Column | Type | Nullable | Description |
|---|---|---|---|
| id | uuid | NO | Expense ID; primary key |
| expense_date | date | YES | Expense date |
| amount | numeric | NO | Expense amount |
| comment | text | YES | Expense description |
| created_at | timestamptz | YES | Creation timestamp |

### 2.5 Application Users and Permissions

#### Table: `users`
Stores application user accounts and roles.

| Column | Type | Nullable | Description |
|---|---|---|---|
| id | uuid | NO | User ID; primary key |
| email | text | NO | User email |
| role | text | NO | Application role |
| firebase_uid | text | YES | Firebase user identifier |

#### Table: `print_label_permissions`
Stores email addresses authorized for printing labels.

| Column | Type | Nullable | Description |
|---|---|---|---|
| email | text | NO | Authorized email |
| created_at | timestamptz | NO | Creation timestamp |

## 3. Foreign Key Relationships

Use these relationships when generating JOIN queries.

| Source Table | Source Column | Referenced Table | Referenced Column |
|---|---|---|---|
| daily_orders | customer_id | customers | id |
| payment_logs | order_id | daily_orders | id |
| recurring_order_skips | customer_id | customers | id |
| customer_deposits | customer_id | customers | id |
| customer_deposit_allocations | deposit_id | customer_deposits | id |
| customer_deposit_allocations | daily_order_id | daily_orders | id |
| customer_meal_deposit_applications | customer_id | customers | id |
| customers | area_id | customer_areas | id |
| customer_account_settings | customer_id | customers | id |


## 4. Business Logic and Financial Semantics

### 4.1 Order Amounts

- `daily_orders.total_amount` represents the current outstanding order amount after deposit applications.
- Applying a customer deposit reduces `daily_orders.total_amount`.
- The original order charge is not directly stored in `daily_orders`.
- To reconstruct the original order charge, add the deposit allocations associated with that order back to its current `total_amount`.

**Formula:**

`Original Order Charge = Current Order Total + Total Deposit Allocations`

Example:
- Original meal charge: ₹100
- Deposit allocated: ₹40
- Current `daily_orders.total_amount`: ₹60
- Reconstructed original charge: ₹100

Do not interpret `daily_orders.total_amount` as the original order charge or as the amount paid.

### 4.2 Customer Deposits

Table: `customer_deposits`

- `amount` is the original amount added to the customer's deposit.
- `remaining_amount` is the unused balance of that deposit.
- Initially, `remaining_amount` equals `amount`.
- Applying a deposit to an order decreases `remaining_amount`.
- Reversing or deleting an allocation restores the corresponding amount.
- Allocations and remaining-balance updates are performed atomically in database RPC calls or reversal triggers.
- A deposit can be partially consumed across multiple orders.

Example:

```text
A customer adds a ₹500 deposit.

customer_deposits:
amount           = 500
remaining_amount = 500
```

After ₹200 is applied to a meal:

```text
amount           = 500
remaining_amount = 300
```

**Important:** `customer_deposits.amount` is the historical deposit payment. It must not be confused with the remaining balance.

### 4.3 Deposit Allocations

Table: `customer_deposit_allocations`

- Links a deposit to a specific daily order.
- `deposit_id` references `customer_deposits.id`.
- `daily_order_id` references `daily_orders.id`.
- `amount` is the portion of the deposit applied to that order.
- The allocation amount cannot exceed the deposit's remaining balance.
- A deposit can have allocations to several orders.
- Each deposit/order pair has one allocation record.
- Reversing an allocation restores the deposit balance and removes or reduces the allocation.

Example:

```text
Deposit: ₹500
Order A: ₹200 allocated
Order B: ₹150 allocated
Unused deposit balance: ₹150
```

Allocation records:

```text
deposit_id = 10, daily_order_id = 101, amount = 200
deposit_id = 10, daily_order_id = 102, amount = 150
```

### 4.4 Meal Deposit Applications

Table: `customer_meal_deposit_applications`

- Stores the aggregate deposit amount applied for a customer, order date, and meal type.
- The primary key is `(customer_id, order_date, meal_type)`.
- `applied_amount` should agree with the deposit allocations for that customer, date, and meal.
- It is updated when allocations are applied or reversed.
- It is a reporting aggregate, not an additional payment transaction.
- It must not be combined with allocation records in the same total.

Example:

```text
Customer: 10
Date: 2026-12-16
Meal: Lunch
Applied allocations: ₹200 + ₹150
applied_amount: ₹350
```

### 4.5 Payment and Charge Recording

- New customer payments or deposits are recorded in `customer_deposits.amount`.
- Deposit utilization is recorded in `customer_deposit_allocations.amount`.
- `daily_orders.total_amount` is the order amount after deposit allocations have been applied.
- Original order charges can be reconstructed as:

```sql
daily_orders.total_amount
+ COALESCE(SUM(customer_deposit_allocations.amount), 0)
```

- `daily_orders.is_paid` is a payment status flag, not an amount.
- The former `customer_account_payments` table was migrated into `customer_deposits` and dropped.
- There is no `payment_logs` table in the current application schema.
- Neither `daily_orders.payment_amount` nor `daily_orders.amount_paid` exists in the current repository.

## 5. Financial Query Generation Rules

1. Use `customer_deposits.amount` to calculate deposited funds.
2. Use `customer_deposits.remaining_amount` to calculate unused deposit balances.
3. Use `customer_deposit_allocations.amount` to calculate deposit utilization.
4. Use `customer_meal_deposit_applications.applied_amount` only for customer, date, and meal aggregate summaries.
5. Reconstruct an order's original charge using:

```sql
daily_orders.total_amount
+ COALESCE(SUM(customer_deposit_allocations.amount), 0)
```

The allocation sum must be grouped by order.

6. Do not assume `daily_orders.total_amount` is the original gross charge.
7. Do not count deposit allocations as new customer payments.
8. Never add `customer_deposits.amount` and allocation amounts as one combined payment total.
9. Do not reference `payment_logs` or `customer_account_payments`.
10. Do not sum both `customer_deposit_allocations.amount` and `customer_meal_deposit_applications.applied_amount`; they represent the same utilization at different aggregation levels.
11. Use `daily_orders.is_paid` for status, not as an amount.
12. Do not update `customer_deposits.remaining_amount` directly outside a controlled transaction unless the allocation and reversal are being handled explicitly.

## Example: Calculations

### Total deposited funds

```sql
SELECT COALESCE(SUM(amount), 0) AS total_deposited
FROM public.customer_deposits
WHERE customer_id = $customer_id;
```

### Total unused deposit balance

```sql
SELECT COALESCE(SUM(remaining_amount), 0) AS unused_balance
FROM public.customer_deposits
WHERE customer_id = $customer_id;
```

### Total deposit utilization for one order

```sql
SELECT COALESCE(SUM(amount), 0) AS allocated_amount
FROM public.customer_deposit_allocations
WHERE daily_order_id = $daily_order_id;
```

### Original order charge

```sql
SELECT
  orders.id,
  orders.total_amount
    + COALESCE(SUM(allocations.amount), 0) AS original_charge
FROM public.daily_orders AS orders
LEFT JOIN public.customer_deposit_allocations AS allocations
  ON allocations.daily_order_id = orders.id
WHERE orders.id = $daily_order_id
GROUP BY orders.id, orders.total_amount;
```

## 6. Financial Metric Definitions

| Business metric | Calculation |
|---|---|
| Original order charges | Current order total + allocated deposit amount |
| Unused customer deposits | SUM of `customer_deposits.remaining_amount` |
| Total deposits received | SUM of `customer_deposits.amount` |
| Deposits utilized | SUM of `customer_deposit_allocations.amount` |
| Deposit applied per meal | `customer_meal_deposit_applications.applied_amount` |
| Current order balance | `daily_orders.total_amount` |

**Important distinction:** These metrics represent different financial concepts. Deposits received, deposits utilized, outstanding order balances and original meal charges must not be treated as interchangeable revenue or payment figures.

## 7. Implementation and Query Safety

- Use `daily_orders`, `customer_deposits`, `customer_deposit_allocations` and `customer_meal_deposit_applications` for financial queries.
- Aggregate allocations by `daily_order_id` before joining them to orders to avoid row multiplication.
- Aggregate deposits by `customer_id` before joining them to customer-level summaries.
- Do not sum both allocation records and meal application records as separate financial transactions.
- Treat database RPC operations as the authoritative mechanism for applying and reversing deposits.
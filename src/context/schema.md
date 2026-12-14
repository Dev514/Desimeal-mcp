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

- `amount` represents the original amount deposited by the customer.
- `remaining_amount` represents the currently unused deposit balance.
- Initially, `remaining_amount` equals `amount`.
- When a deposit is allocated to an order, `remaining_amount` decreases.
- When an allocation is reversed, `remaining_amount` increases.
- Deposit allocation and balance updates happen transactionally through database RPC operations.

**Important:** A deposit is a customer payment, whereas an allocation is the utilization of an already-recorded deposit. Never count both as separate revenue or payments.

### 4.3 Deposit Allocations

Table: `customer_deposit_allocations`

- Records how much of a deposit was applied to a specific daily order.
- `deposit_id` references `customer_deposits.id`.
- `daily_order_id` references `daily_orders.id`.
- `amount` represents the portion of the deposit allocated to that order.
- Allocations reduce the corresponding deposit's `remaining_amount`.
- Reversing an allocation restores the unused deposit balance.

### 4.4 Meal Deposit Applications

Table: `customer_meal_deposit_applications`

- Represents the total deposit amount applied for a particular customer, order date and meal type.
- `applied_amount` is an aggregate application amount.
- It is updated when deposit allocations are applied or reversed.
- It is NOT an individual payment transaction.
- It is NOT an order's paid-amount field.

### 4.5 Payment Recording

- New customer payments are recorded in `customer_deposits.amount`.
- Deposit utilization is recorded in `customer_deposit_allocations`.
- The older `customer_account_payments` table was migrated into the deposit system and dropped.
- There is no `payment_logs` table in the current application schema.
- Do not generate SQL referencing `payment_logs` or `customer_account_payments`.

## 5. Financial Query Generation Rules

When generating financial queries, follow these rules:

1. Calculate original order charges using `daily_orders.total_amount + SUM(customer_deposit_allocations.amount)` grouped by order.
2. Use `customer_deposits.amount` to calculate deposited funds.
3. Use `customer_deposits.remaining_amount` to calculate unused customer deposit balances.
4. Use `customer_deposit_allocations.amount` to calculate deposit utilization.
5. Use `customer_meal_deposit_applications.applied_amount` for customer/date/meal deposit application summaries.
6. Never count deposit allocations as new payments.
7. Never add `customer_deposits.amount` and allocation amounts when calculating total customer payments.
8. Do not assume that `daily_orders.total_amount` represents the original order value.
9. Do not reference `payment_logs` or `customer_account_payments`.
10. Avoid double-counting deposit applications when combining allocations and meal application records.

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
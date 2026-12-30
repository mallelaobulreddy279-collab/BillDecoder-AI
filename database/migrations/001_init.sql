create table bills (
  id uuid primary key default gen_random_uuid(),
  user_id uuid not null references auth.users(id) on delete cascade,
  merchant_name text, invoice_number text, bill_date date, currency text default 'INR',
  subtotal numeric(12,2), tax_total numeric(12,2), grand_total numeric(12,2),
  file_path text, processing_status text default 'uploaded', created_at timestamptz default now()
);
create table bill_items (
  id uuid primary key default gen_random_uuid(),
  bill_id uuid not null references bills(id) on delete cascade,
  description text, quantity numeric, unit_price numeric(12,2), line_total numeric(12,2), tax_amount numeric(12,2)
);
create index on bills(user_id);
create index on bill_items(bill_id);
alter table bills enable row level security;
alter table bill_items enable row level security;
create policy own_bills on bills using (user_id = auth.uid()) with check (user_id = auth.uid());
create policy own_items on bill_items using (exists (select 1 from bills b where b.id = bill_id and b.user_id = auth.uid()));

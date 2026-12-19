-- Deadline balancing review: run once in Supabase > SQL Editor.
-- Anyone with the page link (anon key) can read marks, add marks and change marks.
-- Nobody using the page can delete anything, and every mark needs a name.

create table if not exists public.reviews (
  key        text primary key check (char_length(key) between 1 and 200),
  status     text not null default '' check (status in ('', 'ok', 'chg', 'dis', 'term')),
  note       text not null default '' check (char_length(note) <= 500),
  reviewer   text not null check (char_length(btrim(reviewer)) between 1 and 40),
  updated_at timestamptz not null default now()
);

-- Append-only history of every mark (who, what, when).
create table if not exists public.review_log (
  id         bigint generated always as identity primary key,
  key        text not null check (char_length(key) between 1 and 200),
  status     text not null default '' check (status in ('', 'ok', 'chg', 'dis', 'term')),
  note       text not null default '' check (char_length(note) <= 500),
  reviewer   text not null check (char_length(btrim(reviewer)) between 1 and 40),
  created_at timestamptz not null default now()
);

create index if not exists reviews_updated_at on public.reviews (updated_at);

-- The server sets the time, so the page can't fake it.
create or replace function public.reviews_touch() returns trigger
language plpgsql as $$
begin
  new.updated_at := now();
  return new;
end $$;

drop trigger if exists reviews_touch on public.reviews;
create trigger reviews_touch before insert or update on public.reviews
for each row execute function public.reviews_touch();

alter table public.reviews    enable row level security;
alter table public.review_log enable row level security;

drop policy if exists "anyone reads"   on public.reviews;
drop policy if exists "anyone adds"    on public.reviews;
drop policy if exists "anyone updates" on public.reviews;
create policy "anyone reads"   on public.reviews for select to anon using (true);
create policy "anyone adds"    on public.reviews for insert to anon with check (true);
create policy "anyone updates" on public.reviews for update to anon using (true) with check (true);

drop policy if exists "anyone reads log" on public.review_log;
drop policy if exists "anyone adds log"  on public.review_log;
create policy "anyone reads log" on public.review_log for select to anon using (true);
create policy "anyone adds log"  on public.review_log for insert to anon with check (true);

-- No delete policy on either table, and no update on the log: those are refused for the page.
revoke delete, truncate on public.reviews, public.review_log from anon, authenticated;
revoke update on public.review_log from anon, authenticated;

-- Table access for the page (new Supabase projects don't grant this automatically).
grant usage on schema public to anon;
grant select, insert, update on public.reviews to anon;
grant select, insert on public.review_log to anon;
grant usage, select on all sequences in schema public to anon;

-- 2027-01-02 · Customer 4-digit PIN for phone login (no SMS), forgotten PIN = request approved by an admin
--
-- Until now anyone who typed a customer's phone number got that account (no OTP: no SMS provider).
-- Now, with the switch on (app_settings.customer_pin, admin → Settings):
--   * a number with no PIN yet logs in as before; the site then makes the customer set a 4-digit PIN;
--   * a number WITH a PIN: a new phone/computer needs that PIN (customer_pin_login). The device that is
--     already logged in / linked needs nothing. customer_phone_login refuses such a number without a fresh
--     PIN check (code PIN_REQUIRED) — checked in the DB, not just the page;
--   * 5 wrong PINs → 30 min lock (the account is told); 10 → locked until the PIN is reset;
--   * forgot PIN → customer_pin_forgot(phone, new PIN): stores only a bcrypt hash; admins are notified;
--     admin → Settings → PIN requests: call the customer's number first, then approve → that PIN works.
-- Off by default: turn it on only after the new customer site (index.html) is on Hostinger.
-- PIN hashes live in customer_pins (never in customers, which many functions return whole).
-- Tables get no grants (see 20261004a lockdown): everything goes through these functions.

-- own table, not columns on customers: many functions send to_jsonb(customers row) to browsers
create table if not exists public.customer_pins (
  customer_id uuid primary key references public.customers(id) on delete cascade,
  pin_hash text not null,
  set_at timestamptz not null default now(),
  fails int not null default 0,
  locked_until timestamptz
);
alter table public.customer_pins enable row level security;

create table if not exists public.customer_pin_passes (
  id bigserial primary key,
  auth_user_id uuid not null,
  customer_id uuid not null references public.customers(id) on delete cascade,
  created_at timestamptz not null default now()
);
create index if not exists customer_pin_passes_user on public.customer_pin_passes (auth_user_id, customer_id, created_at);
alter table public.customer_pin_passes enable row level security;

create table if not exists public.customer_pin_requests (
  id uuid primary key default gen_random_uuid(),
  customer_id uuid not null references public.customers(id) on delete cascade,
  phone text not null,
  name_typed text,
  new_hash text not null,
  requested_by uuid,
  status text not null default 'pending' check (status in ('pending','approved','rejected','replaced')),
  created_at timestamptz not null default now(),
  decided_at timestamptz,
  decided_by uuid
);
create index if not exists customer_pin_requests_status on public.customer_pin_requests (status, created_at desc);
alter table public.customer_pin_requests enable row level security;

insert into app_settings(key, value) values ('customer_pin', 'false'::jsonb)
on conflict (key) do nothing;

create or replace function public.customer_pin_on() returns boolean
language sql stable security definer set search_path = public, pg_temp as $$
  select coalesce((select (value #>> '{}')::boolean from app_settings where key = 'customer_pin'), false)
$$;
revoke execute on function public.customer_pin_on() from public, anon, authenticated;

create or replace function public.rb_pin_ok(p_pin text) returns boolean
language sql immutable set search_path = public, pg_temp as $$
  select coalesce(p_pin, '') ~ '^[0-9]{4}$' and p_pin not in ('0000','1111','2222','3333','4444','5555','6666','7777','8888','9999','1234','4321')
$$;
revoke execute on function public.rb_pin_ok(text) from public, anon, authenticated;

-- same signature as before (no second overload): now also says whether PINs are on
create or replace function public.customer_login_config() returns jsonb
language sql stable security definer set search_path = public, pg_temp as $$
  select jsonb_build_object('ok', true, 'data', jsonb_build_object('otp', customer_otp_on(), 'pin', customer_pin_on()))
$$;
revoke execute on function public.customer_login_config() from public;
grant execute on function public.customer_login_config() to anon, authenticated;

-- what the login screen needs to know about a typed number (no name, nothing private)
create or replace function public.customer_phone_status(p_phone text) returns jsonb
language plpgsql stable security definer set search_path = public, pg_temp as $$
declare ph text := regexp_replace(coalesce(p_phone,''), '[^0-9]', '', 'g'); c customers; k customer_pins; mine boolean; pend boolean;
begin
  if length(ph) <> 10 then return jsonb_build_object('ok', false, 'msg', tr('Sahi 10-digit number daalo', 'Sahi 10-digit number daalo')); end if;
  select * into c from customers where phone = ph;
  select * into k from customer_pins where customer_id = c.id;
  mine := coalesce(c.id is not null and c.id = my_customer_id(), false);
  pend := c.id is not null and exists (select 1 from customer_pin_requests where customer_id = c.id and status = 'pending');
  return jsonb_build_object('ok', true, 'data', jsonb_build_object(
    'pin_on', customer_pin_on(),
    'exists', c.id is not null,
    'has_pin', k.customer_id is not null,
    'needs_pin', customer_pin_on() and k.customer_id is not null and not mine,
    'locked_min', case when k.locked_until = 'infinity' then 99999
                       when k.locked_until > now() then ceil(extract(epoch from (k.locked_until - now())) / 60) end,
    'request_pending', pend));
end $$;
revoke execute on function public.customer_phone_status(text) from public;
grant execute on function public.customer_phone_status(text) to anon, authenticated;

-- login on a new device with the number's PIN: checks the PIN, then does the normal phone login
create or replace function public.customer_pin_login(p_name text, p_phone text, p_pin text) returns jsonb
language plpgsql security definer set search_path = public, pg_temp as $$
declare ph text := regexp_replace(coalesce(p_phone,''), '[^0-9]', '', 'g'); c customers; k customer_pins;
begin
  if auth.uid() is null then return jsonb_build_object('ok', false, 'msg', tr('Session nahi mila — dubara try karo', 'Session nahi mila — dubara try karo')); end if;
  select * into c from customers where phone = ph;
  select * into k from customer_pins where customer_id = c.id;
  if c.id is null or k.customer_id is null then
    return customer_phone_login(p_name, p_phone);            -- no PIN on this number: the normal login
  end if;
  if k.locked_until > now() then
    return jsonb_build_object('ok', false, 'code', 'PIN_LOCKED', 'msg',
      tr('Bahut baar galat PIN — thodi der baad try karo ya "PIN bhool gaye" dabao', 'Too many wrong PINs — try again later or tap "Forgot PIN"'));
  end if;
  if extensions.crypt(coalesce(p_pin,''), k.pin_hash) <> k.pin_hash then
    update customer_pins set fails = fails + 1,
        locked_until = case when fails + 1 >= 10 then 'infinity'::timestamptz
                            when fails + 1 >= 5 then now() + interval '30 minutes' else locked_until end
     where customer_id = c.id;
    if k.fails + 1 = 5 then
      begin
        perform notify_bi(c.auth_user_id, 'customer', 'pin_locked', '🔐 गलत PIN की कोशिश', '🔐 Wrong PIN attempts',
          'किसी ने आपके नंबर से 5 बार गलत PIN डाला। आपका खाता 30 मिनट के लिए रोका गया है। अगर यह आप नहीं थे, तो हमें बताएँ।',
          'Someone entered a wrong PIN 5 times for your number. Your account is paused for 30 minutes. If this was not you, tell us.', null);
      exception when others then null;
      end;
    end if;
    return jsonb_build_object('ok', false, 'code', case when k.fails + 1 >= 5 then 'PIN_LOCKED' else 'PIN_WRONG' end,
      'msg', case when k.fails + 1 >= 5
                  then tr('Bahut baar galat PIN — thodi der baad try karo ya "PIN bhool gaye" dabao', 'Too many wrong PINs — try again later or tap "Forgot PIN"')
                  else tr('Galat PIN', 'Wrong PIN') end,
      'left', greatest(0, 5 - (k.fails + 1)));
  end if;
  update customer_pins set fails = 0, locked_until = null where customer_id = c.id;
  insert into customer_pin_passes (auth_user_id, customer_id) values (auth.uid(), c.id);
  return customer_phone_login(p_name, p_phone);
end $$;
revoke execute on function public.customer_pin_login(text, text, text) from public, anon;
grant execute on function public.customer_pin_login(text, text, text) to authenticated;

-- set / change the logged-in customer's PIN: first time freely; later only with the old PIN
create or replace function public.customer_set_pin(p_pin text, p_old_pin text default null) returns jsonb
language plpgsql security definer set search_path = public, pg_temp as $$
declare cid uuid := my_customer_id(); k customer_pins;
begin
  if cid is null then return jsonb_build_object('ok', false, 'msg', tr('Pehle login karo','Please log in first')); end if;
  if not rb_pin_ok(p_pin) then
    return jsonb_build_object('ok', false, 'code', 'PIN_WEAK', 'msg', tr('4 ank ka PIN chuno (1234, 0000 jaise nahi)', 'Choose a 4-digit PIN (not 1234, 0000 or similar)'));
  end if;
  select * into k from customer_pins where customer_id = cid;
  if k.customer_id is not null and (p_old_pin is null or extensions.crypt(p_old_pin, k.pin_hash) <> k.pin_hash) then
    return jsonb_build_object('ok', false, 'code', 'PIN_WRONG', 'msg', tr('Purana PIN galat hai', 'The old PIN is wrong'));
  end if;
  insert into customer_pins (customer_id, pin_hash) values (cid, extensions.crypt(p_pin, extensions.gen_salt('bf', 8)))
  on conflict (customer_id) do update set pin_hash = excluded.pin_hash, set_at = now(), fails = 0, locked_until = null;
  return jsonb_build_object('ok', true, 'data', jsonb_build_object('has_pin', true));
end $$;
revoke execute on function public.customer_set_pin(text, text) from public, anon;
grant execute on function public.customer_set_pin(text, text) to authenticated;

-- does the logged-in customer have a PIN? (the site asks once after login)
create or replace function public.customer_pin_state() returns jsonb
language sql stable security definer set search_path = public, pg_temp as $$
  select jsonb_build_object('ok', true, 'data', jsonb_build_object('pin_on', customer_pin_on(),
    'has_pin', exists (select 1 from customer_pins where customer_id = my_customer_id())))
$$;
revoke execute on function public.customer_pin_state() from public, anon;
grant execute on function public.customer_pin_state() to authenticated;

-- forgot PIN: the new PIN waits for an admin (who calls the number first)
create or replace function public.customer_pin_forgot(p_phone text, p_pin text, p_name text default null) returns jsonb
language plpgsql security definer set search_path = public, pg_temp as $$
declare ph text := regexp_replace(coalesce(p_phone,''), '[^0-9]', '', 'g'); c customers; r record;
begin
  if auth.uid() is null then return jsonb_build_object('ok', false, 'msg', tr('Session nahi mila — dubara try karo', 'Session nahi mila — dubara try karo')); end if;
  if not rb_pin_ok(p_pin) then
    return jsonb_build_object('ok', false, 'code', 'PIN_WEAK', 'msg', tr('4 ank ka PIN chuno (1234, 0000 jaise nahi)', 'Choose a 4-digit PIN (not 1234, 0000 or similar)'));
  end if;
  select * into c from customers where phone = ph;
  if c.id is null then return jsonb_build_object('ok', false, 'msg', tr('Is number ka account nahi hai', 'There is no account with this number')); end if;
  if (select count(*) from customer_pin_requests where phone = ph and created_at > now() - interval '1 day') >= 3 then
    return jsonb_build_object('ok', false, 'msg', tr('Aaj ke liye bahut requests — RozBazaar team aapko call karegi', 'Too many requests today — the RozBazaar team will call you'));
  end if;
  update customer_pin_requests set status = 'replaced', decided_at = now() where customer_id = c.id and status = 'pending';
  insert into customer_pin_requests (customer_id, phone, name_typed, new_hash, requested_by)
  values (c.id, ph, left(trim(coalesce(p_name,'')), 80), extensions.crypt(p_pin, extensions.gen_salt('bf', 8)), auth.uid());
  for r in select auth_user_id from admins loop
    begin
      perform team_notify(r.auth_user_id, 'admin', 'customer_pin', '🔑 ' || coalesce(nullif(c.name,''), 'Customer') || ' (' || ph || '): PIN bhool gaye',
        'Pehle is number pe call karo, phir Admin → Settings → PIN requests me approve karo');
    exception when others then null;
    end;
  end loop;
  return jsonb_build_object('ok', true, 'msg', tr('Request chali gayi — RozBazaar team call karke approve karegi', 'Request sent — the RozBazaar team will call you and approve it'));
end $$;
revoke execute on function public.customer_pin_forgot(text, text, text) from public, anon;
grant execute on function public.customer_pin_forgot(text, text, text) to authenticated;

-- admin: PIN switch + requests
create or replace function public.admin_set_customer_pin(p_on boolean) returns jsonb
language plpgsql security definer set search_path = public, pg_temp as $$
begin
  perform admin_guard();
  insert into app_settings(key, value, updated_at, updated_by) values ('customer_pin', to_jsonb(coalesce(p_on,false)), now(), auth.uid())
  on conflict (key) do update set value = excluded.value, updated_at = now(), updated_by = auth.uid();
  return jsonb_build_object('ok', true, 'data', jsonb_build_object('pin', coalesce(p_on,false)));
end $$;
revoke execute on function public.admin_set_customer_pin(boolean) from public, anon;
grant execute on function public.admin_set_customer_pin(boolean) to authenticated;

create or replace function public.admin_customer_pin_requests() returns jsonb
language plpgsql stable security definer set search_path = public, pg_temp as $$
begin
  perform admin_guard();
  return jsonb_build_object('ok', true, 'data', jsonb_build_object(
    'pin_on', customer_pin_on(),
    'with_pin', (select count(*) from customer_pins),
    'customers', (select count(*) from customers),
    'requests', coalesce((select jsonb_agg(x order by x.created_at desc) from (
      select q.id, q.phone, q.name_typed, q.status, q.created_at, q.decided_at, c.name as customer_name,
             (select count(*) from bookings b where b.customer_id = q.customer_id) as orders
        from customer_pin_requests q join customers c on c.id = q.customer_id
       where q.status = 'pending' or q.created_at > now() - interval '30 days'
       order by q.created_at desc limit 100) x), '[]'::jsonb)));
end $$;
revoke execute on function public.admin_customer_pin_requests() from public, anon;
grant execute on function public.admin_customer_pin_requests() to authenticated;

create or replace function public.admin_decide_customer_pin_request(p_request uuid, p_approve boolean) returns jsonb
language plpgsql security definer set search_path = public, pg_temp as $$
declare q customer_pin_requests; uid uuid;
begin
  perform admin_guard();
  select * into q from customer_pin_requests where id = p_request;
  if q.id is null then return jsonb_build_object('ok', false, 'msg', 'Request nahi mili'); end if;
  if q.status <> 'pending' then return jsonb_build_object('ok', false, 'msg', 'Is request pe pehle hi faisla ho chuka'); end if;
  if p_approve then
    insert into customer_pins (customer_id, pin_hash) values (q.customer_id, q.new_hash)
    on conflict (customer_id) do update set pin_hash = excluded.pin_hash, set_at = now(), fails = 0, locked_until = null;
  end if;
  update customer_pin_requests set status = case when p_approve then 'approved' else 'rejected' end, decided_at = now(), decided_by = auth.uid()
   where id = q.id;
  select auth_user_id into uid from customers where id = q.customer_id;
  begin
    perform notify_bi(uid, 'customer', 'pin_' || case when p_approve then 'approved' else 'rejected' end,
      case when p_approve then '🔑 नया PIN चालू' else '🔑 PIN बदलने की रिक्वेस्ट रद्द' end,
      case when p_approve then '🔑 New PIN is on' else '🔑 PIN change request declined' end,
      case when p_approve then 'अब अपने नए PIN से लॉगिन करें।' else 'पुराना PIN ही चलेगा। मदद के लिए RozBazaar से बात करें।' end,
      case when p_approve then 'Log in with your new PIN now.' else 'Your old PIN still works. Talk to RozBazaar for help.' end, null);
  exception when others then null;
  end;
  perform log_action(case when p_approve then 'customer_pin_approved' else 'customer_pin_rejected' end, 'customer', q.customer_id, null);
  return jsonb_build_object('ok', true, 'msg', case when p_approve then 'Approve — naya PIN ab chalega' else 'Request reject ho gayi' end);
end $$;
revoke execute on function public.admin_decide_customer_pin_request(uuid, boolean) from public, anon;
grant execute on function public.admin_decide_customer_pin_request(uuid, boolean) to authenticated;

-- customer_phone_login: with PINs on, a number that has a PIN needs a PIN check from THIS device
-- (a device that already owns / is linked to the account does not). Patched into the live body, so
-- nothing else in it changes. Safe to run twice.
do $$
declare d text; nd text;
begin
  d := pg_get_functiondef('public.customer_phone_login(text,text)'::regprocedure);
  if position('PIN_REQUIRED' in d) > 0 then return; end if;
  nd := regexp_replace(d,
    '(select \* into existing_own from customers where auth_user_id = auth\.uid\(\);)',
    $r$\1
  if customer_pin_on() and c.id is not null and exists (select 1 from customer_pins k where k.customer_id = c.id) and c.id is distinct from my_customer_id()
     and not exists (select 1 from customer_pin_passes p where p.auth_user_id = auth.uid() and p.customer_id = c.id
                      and p.created_at > now() - interval '10 minutes') then
    return jsonb_build_object('ok', false, 'code', 'PIN_REQUIRED', 'msg', tr('Is number ka PIN daalo', 'Enter the PIN for this number'));
  end if;$r$);
  if nd = d then raise exception 'customer_phone_login: pattern not found — nothing changed'; end if;
  execute nd;
end $$;

insert into msg_i18n(roman, hi, en)
select v.roman, v.hi, v.en from (values
  ('Is number ka PIN daalo', 'इस नंबर का PIN डालें', 'Enter the PIN for this number'),
  ('Galat PIN', 'गलत PIN', 'Wrong PIN'),
  ('Purana PIN galat hai', 'पुराना PIN गलत है', 'The old PIN is wrong'),
  ('4 ank ka PIN chuno (1234, 0000 jaise nahi)', '4 अंकों का PIN चुनें (1234, 0000 जैसा नहीं)', 'Choose a 4-digit PIN (not 1234, 0000 or similar)'),
  ('Bahut baar galat PIN — thodi der baad try karo ya "PIN bhool gaye" dabao', 'कई बार गलत PIN — थोड़ी देर बाद कोशिश करें या "PIN भूल गए" दबाएँ', 'Too many wrong PINs — try again later or tap "Forgot PIN"'),
  ('Is number ka account nahi hai', 'इस नंबर का कोई खाता नहीं है', 'There is no account with this number'),
  ('Aaj ke liye bahut requests — RozBazaar team aapko call karegi', 'आज के लिए बहुत रिक्वेस्ट — RozBazaar टीम आपको कॉल करेगी', 'Too many requests today — the RozBazaar team will call you'),
  ('Request chali gayi — RozBazaar team call karke approve karegi', 'रिक्वेस्ट चली गई — RozBazaar टीम कॉल करके मंज़ूरी देगी', 'Request sent — the RozBazaar team will call you and approve it')
) v(roman, hi, en)
where not exists (select 1 from msg_i18n m where m.roman = v.roman);

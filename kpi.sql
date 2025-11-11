-- Load warehouse tables into sql lite


-- Get error rate
select round(sum(rejected_rows)  * 100/  sum(total_rows), 2)  as total_error_rate  from all_logs

-- output: 11.0


-- Top zip codes by number of members
-- Note: mock data reused here by logically this is fine.
select zip5, count(DISTINCT member_id) no_of_members from all_clients group by zip5 order by no_of_members desc

-- expected output: 
-- 94107	1
-- 94105	1
-- 10021	1
-- 10011	1
-- 10009	1
-- 10005	1
-- 10001	1


-- total members per client:
select client_id, count(distinct member_id) tot_members from  all_clients GROUP by client_id

-- expected output: 
client1	7
client2	7
client3	7


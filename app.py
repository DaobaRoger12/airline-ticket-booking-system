from flask import Flask, render_template, request, redirect, url_for, session,flash
import mysql.connector
from config import DB_CONFIG, SECRET_KEY
import hashlib
import string, sys, random
from dateutil.relativedelta import relativedelta  # 记得安装 python-dateutil 库

app = Flask(__name__)
app.secret_key = SECRET_KEY

# MySQL connection
conn = mysql.connector.connect(**DB_CONFIG)

from datetime import datetime, timedelta

# # 在配置中添加调试时间（可随时修改）

# class Config:
#     DEBUG_DATE = datetime(2017, 3, 1, 1, 1, 1)  # 预设当前时间
#     USE_DEBUG_DATE = True              # 是否启用调试时间

# app.config.from_object(Config)


# 创建自定义日期函数
def get_current_date():
    return app.config['DEBUG_DATE'] if app.config.get('USE_DEBUG_DATE',None) else datetime.now()

# 注册到Jinja环境
@app.context_processor
def inject_current_date():
    return {'current_date': get_current_date()}

@app.template_filter('datetimeformat')
def datetimeformat(value, format='%Y-%m-%d %H:%M'):
    if isinstance(value, datetime):
        return value.strftime(format)
    return value  # Fallback: return as-is if not datetime

@app.route('/')
def hello():
    if 'email' in session and 'user_type' in session:
        if session['user_type'] == 'staff':
            return redirect(url_for('staffHome'))
        return redirect(f'/home/{session["user_type"]}/{session["email"]}')
    return render_template('index.html')

@app.route('/login')
def login():
	return render_template('login.html')

@app.route('/register')
def register():
	return render_template('register.html')

#Authenticates the register
@app.route('/registerAuth', methods=['GET', 'POST'])
def registerAuth():
	#grabs information from the forms
    email = request.form['email']
    user_type = request.form['user_type']
    password = request.form['password']
    password = hashlib.md5(password.encode()).hexdigest()
	#cursor used to send queries
    cursor = conn.cursor(dictionary=True)
    if user_type == 'customer':
        cursor.execute("SELECT * FROM customer WHERE email=%s", (email,))
        user = cursor.fetchone()
        if(user):
            #If the previous query returns data, then user exists
            error = "This user already exists"
            return render_template('register.html', error = error)
        else:

            name = request.form['name']
            building_number = request.form['building_number']
            street = request.form['street']
            city = request.form['city']
            state = request.form['state']
            phone_number = request.form['phone_number']
            passport_number = request.form['passport_number']
            passport_expiration = request.form['passport_expiration']
            passport_country = request.form['passport_country']
            date_of_birth = request.form['customer_birth']

            ins = """
            INSERT INTO customer (email, name, password, building_number, street, city, state,
                                phone_number, passport_number, passport_expiration,
                                passport_country, date_of_birth)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
            """
            cursor.execute(ins, (email, name, password, building_number, street, city, state, 
                                phone_number, passport_number, passport_expiration, passport_country, date_of_birth))
            conn.commit()
            cursor.close()
            return redirect('/')
    
    elif user_type == 'agent':
        cursor.execute("SELECT * FROM booking_agent WHERE email=%s", (email,))
        user = cursor.fetchone()
        if(user):
            #If the previous query returns data, then user exists
            error = "This user already exists"
            return render_template('register.html', error = error)
        else:

            booking_agent_id = request.form['booking_agent_id']

            ins = "INSERT INTO booking_agent VALUES('{}', '{}','{}')"
            cursor.execute(ins.format(email, password,booking_agent_id))
            conn.commit()
            cursor.close()
            return redirect('/')
        


    elif user_type == 'staff':
        # 重点修改staff部分
        username = request.form['username']  # 改从表单获取username
        cursor.execute("SELECT * FROM airline_staff WHERE username=%s", (username,))  # 改查username字段
        user = cursor.fetchone()
        if user:
            error = "This username already exists"
            return render_template('register.html', error=error)
        else:
            first_name = request.form['first_name']
            last_name = request.form['last_name']
            airline_name = request.form['airline_name']
            date_of_birth = request.form['staff_birth']
            
            # 使用参数化查询防止SQL注入
            ins = """
                INSERT INTO airline_staff 
                (username, password, first_name, last_name, date_of_birth, airline_name)
                VALUES (%s, %s, %s, %s, %s, %s)
            """
            cursor.execute(ins, (username, password, first_name, last_name, date_of_birth, airline_name))
            conn.commit()
            cursor.close()
            return redirect('/')

    cursor.close()
    return render_template('login.html', error="Invalid credentials.")






     

@app.route('/loginAuth', methods=['GET', 'POST'])
def loginAuth():
    identifier = request.form['identifier']  # email or username
    password = request.form['password']
    user_type = request.form['user_type']
    password_hashed = hashlib.md5(password.encode()).hexdigest()

    cursor = conn.cursor(dictionary=True)
    error = 'Invalid credentials.'

    if user_type == 'customer':
        cursor.execute("SELECT * FROM customer WHERE email=%s AND password=%s", (identifier, password_hashed))
        user = cursor.fetchone()
        if user:
            session['user_type'] = 'customer'
            session['email'] = user['email']
            session['name'] = user['name']
            cursor.close()
            return redirect(url_for('home_customer', email=session['email']))

    elif user_type == 'agent':
        booking_agent_id = request.form.get('booking_agent_id')  # optional field
        cursor.execute("""SELECT * FROM booking_agent 
                          WHERE email=%s AND password=%s AND booking_agent_id=%s""",
                          (identifier, password_hashed, booking_agent_id))
        user = cursor.fetchone()
        if user:
            session['user_type'] = 'agent'
            session['email'] = user['email']
            session['booking_agent_id'] = booking_agent_id
            cursor.close()
            return redirect(url_for('home_agent', email=session['email']))


    elif user_type == 'staff':
        cursor.execute("SELECT * FROM airline_staff WHERE username=%s AND password=%s", (identifier, password_hashed))
        user = cursor.fetchone()
        if user:
            session['user_type'] = 'staff'
            session['username'] = user['username']
            session['airline_name'] = user['airline_name']
            cursor.close()
            return redirect(url_for('staffHome'))

    cursor.close()
    return render_template('login.html', error=error)

@app.route('/home/customer/<email>')
def home_customer(email):
    if session.get('user_type') != 'customer' or session['email']!=email:
        error='You are not a customer. Please correctly login this home page.'
        return render_template('login.html', error = error)

    email = session['email']

    cursor = conn.cursor(dictionary=True)

    try:
        today = Config.DEBUG_DATE
    except:
        today = datetime.today()

    # Query to get the customer's upcoming flights (flights that have not yet departed)
    cursor.execute("""
        SELECT f.*, t.ticket_id FROM ticket t
        JOIN flight f ON t.flight_num = f.flight_num AND t.airline_name = f.airline_name
        JOIN purchases p ON t.ticket_id = p.ticket_id
        WHERE p.customer_email = %s AND f.departure_time > %s
        ORDER BY f.departure_time ASC
        LIMIT 3
                   
    """, (email,today,))
    upcoming_flights = cursor.fetchall()

    # Query to get the customer's past flights (flights that have already departed)
    cursor.execute("""
        SELECT f.*, t.ticket_id FROM ticket t
        JOIN flight f ON t.flight_num = f.flight_num AND t.airline_name = f.airline_name
        JOIN purchases p ON t.ticket_id = p.ticket_id
        WHERE p.customer_email = %s AND f.departure_time <= %s
        ORDER BY f.departure_time DESC
        LIMIT 3
    """, (email,today,))
    past_flights = cursor.fetchall()

    cursor.close()

    return render_template('home_customer.html', name=session['name'], upcoming_flights=upcoming_flights, past_flights=past_flights,email=email)

@app.route('/TrackSpending/<email>', methods=['GET','POST'])
def trackSpending(email):
    if session.get('user_type') != 'customer' or session.get('email',None)!=email:
        error=f'You are not this customer. Please correctly login this home page.'
        return render_template('login.html', error = error)

    
    cursor = conn.cursor(dictionary=True)  # 确保查询结果是字典格式

    if request.method == 'POST':
        
        from_date = request.form['fromdate']
        to_date = request.form['todate']
    else:
        # 默认日期：今天 & 六个月前
        try:
            today = Config.DEBUG_DATE
        except:
            today = datetime.today()

        six_months_ago = today - relativedelta(months=12)
        from_date = six_months_ago.strftime('%Y-%m-%d')
        to_date = today.strftime('%Y-%m-%d')
    # 查询客户在指定日期范围内的消费情况

    querySpending = '''
        SELECT SUM(flight.price) AS total_spent, 
                MONTH(purchases.purchase_date) AS month, 
                YEAR(purchases.purchase_date) AS year
        FROM purchases
        JOIN ticket ON purchases.ticket_id = ticket.ticket_id
        JOIN flight ON ticket.airline_name = flight.airline_name and ticket.flight_num = flight.flight_num
        WHERE purchases.customer_email = %s 
        AND purchases.purchase_date BETWEEN %s AND %s
        GROUP BY YEAR(purchases.purchase_date), MONTH(purchases.purchase_date)
    '''
    
    cursor.execute(querySpending, (email, from_date, to_date))
    spending_data = cursor.fetchall()

    if spending_data:
        # 格式化消费数据，确保没有 None 值
        monthly_spending = {
            f"{data['month']}-{data['year']}": data['total_spent'] if data['total_spent'] is not None else 0
            for data in spending_data
        }
        total_spent = sum(monthly_spending.values())
    else:
        monthly_spending = {}
        total_spent = 0
    cursor.close()  # 确保关闭数据库连接
    print(monthly_spending)
    return render_template('track_spending.html', total_spent=total_spent, monthly_spending=monthly_spending, from_date=from_date, to_date=to_date,email=email)
    
  
    # return render_template('track_spending.html')

    # except mysql.connector.Error as err:
    #     # 错误处理：数据库错误
    #     print(f"Database error: {err}")
    #     return render_template('trackSpending.html', error="An error occurred while retrieving data.")



@app.route('/home/agent/<email>', methods=['GET', 'POST'])
def home_agent(email):
    if 'email' not in session or session['email'] != email or session.get('user_type') != 'agent':
        flash("请先登录代理账号。")
        return redirect(url_for('login'))

    agent_id = session.get('booking_agent_id')

    # 获取时间范围（表单优先，否则默认过去30天）
    start_date = request.form.get('start_date')
    end_date = request.form.get('end_date')
    if not start_date or not end_date:
        end_date_obj = datetime.today()  # 修正：直接使用 datetime 类
        start_date_obj = end_date_obj - timedelta(days=30)  # 修正：使用导入的 timedelta
        start_date = start_date_obj.strftime('%Y-%m-%d')
        end_date = end_date_obj.strftime('%Y-%m-%d')
    else:
        try:
            start_date_obj = datetime.strptime(start_date, '%Y-%m-%d')
            end_date_obj = datetime.strptime(end_date, '%Y-%m-%d')
        except ValueError:
            flash("日期格式错误，请使用 YYYY-MM-DD 格式。")
            return redirect(url_for('home_agent', email=email))

    cursor = conn.cursor(dictionary=True)

    # 获取佣金报告
    cursor.execute("""
       SELECT 
            IFNULL(SUM(flight.price * 0.1), 0) AS total_commission,
            COUNT(ticket.ticket_id) AS total_tickets,
            IFNULL(AVG(flight.price * 0.1), 0) AS avg_commission
        FROM purchases
        JOIN ticket ON purchases.ticket_id = ticket.ticket_id
        JOIN flight ON ticket.airline_name = flight.airline_name AND ticket.flight_num = flight.flight_num
        WHERE purchases.booking_agent_id = %s
        AND purchases.purchase_date BETWEEN %s AND %s;
    """, (agent_id, start_date, end_date))
    commission_data = cursor.fetchone()

    # 获取过去6个月 Top 5 顾客（按购票数）
    cursor.execute("""
        SELECT customer_email AS email, COUNT(*) AS ticket_count
        FROM purchases
        WHERE booking_agent_id = %s
        AND purchase_date >= DATE_SUB(CURDATE(), INTERVAL 6 MONTH)
        GROUP BY customer_email
        ORDER BY ticket_count DESC
        LIMIT 5
    """, (agent_id,))
    top_customers_tickets = cursor.fetchall()

    # 获取过去1年 Top 5 顾客（按佣金）
    cursor.execute("""
        SELECT 
            purchases.customer_email AS email, 
            SUM(flight.price * 0.1) AS total_commission
        FROM purchases
        JOIN ticket ON purchases.ticket_id = ticket.ticket_id
        JOIN flight ON ticket.airline_name = flight.airline_name AND ticket.flight_num = flight.flight_num
        WHERE purchases.booking_agent_id = %s
        AND purchases.purchase_date >= DATE_SUB(CURDATE(), INTERVAL 1 YEAR)
        GROUP BY purchases.customer_email
        ORDER BY total_commission DESC
        LIMIT 5;

    """, (agent_id,))
    top_customers_commission = cursor.fetchall()

    cursor.close()

    return render_template(
        'home_agent.html',
        commission_data=commission_data,
        start_date=start_date,
        end_date=end_date,
        top_tickets=top_customers_tickets,
        top_commission=top_customers_commission
    )



# @app.route('/search', methods=['GET', 'POST'])
# def search_flights():
#     cursor = conn.cursor(dictionary=True)
#     results = []
#     source = destination = date = ''

#     if request.method == 'POST':
#         source = request.form.get('source', '').strip()
#         destination = request.form.get('destination', '').strip()
#         date = request.form.get('date', '').strip()

#         query = """
#             SELECT flight.*, 
#                    dep.airport_city AS dep_city, dep.airport_name AS dep_name,
#                    arr.airport_city AS arr_city, arr.airport_name AS arr_name
#             FROM flight
#             JOIN airport AS dep ON flight.departure_airport = dep.airport_name
#             JOIN airport AS arr ON flight.arrival_airport = arr.airport_name
#             WHERE 1=1
#         """
#         params = []

#         if source:
#             # Check if source is a valid airport or city, and build the query accordingly
#             query += """
#                 AND (
#                     flight.departure_airport LIKE %s 
#                     OR flight.departure_airport IN (
#                         SELECT airport_name FROM airport WHERE airport_city LIKE %s
#                     )
#                 )
#             """
#             params.extend([f"%{source}%", f"%{source}%"])

#         if destination:
#             # Check if destination is a valid airport or city, and build the query accordingly
#             query += """
#                 AND (
#                     flight.arrival_airport LIKE %s 
#                     OR flight.arrival_airport IN (
#                         SELECT airport_name FROM airport WHERE airport_city LIKE %s
#                     )
#                 )
#             """
#             params.extend([f"%{destination}%", f"%{destination}%"])

#         if date:
#             query += " AND DATE(flight.departure_time) = %s"
#             params.append(date)

#         query += " ORDER BY flight.departure_time"

#         cursor.execute(query, tuple(params))
#         results = cursor.fetchall()

#     cursor.close()

#     back_url = '/'
#     if 'user_type' in session:
#         user_type = session['user_type']
#         if 'email' in session:
#             back_url = url_for(f'home_{user_type}', email=session['email'])
#         else:
#             back_url = url_for('hello')  # fallback

#     return render_template('search_flights.html', results=results, back_url=back_url,
#                        source=source, destination=destination, date=date)

@app.route('/search', methods=['GET', 'POST'])
def search_flights():
    cursor = conn.cursor(dictionary=True)
    results = []
    source = destination = date = ''

    source = request.form.get('source', '').strip()
    destination = request.form.get('destination', '').strip()
    early_dep_date = request.form.get('early_dep_date', '').strip()
    late_dep_date = request.form.get('late_dep_date', '').strip()
    early_arr_date = request.form.get('early_arr_date', '').strip()
    late_arr_date = request.form.get('late_arr_date', '').strip()
    num=request.form.get('num','').strip()
    if num:
        num=int(num)


    airline_name = request.form.get('airline_name', '').strip()
    if request.form.get('clear') == '1':
        num = airline_name =source = destination = early_dep_date = late_dep_date = early_arr_date = late_arr_date = ''

    query = """
        SELECT flight.*,
                dep.airport_city AS dep_city, dep.airport_name AS dep_name,
                arr.airport_city AS arr_city, arr.airport_name AS arr_name
        FROM flight
        JOIN airport AS dep ON flight.departure_airport = dep.airport_name
        JOIN airport AS arr ON flight.arrival_airport = arr.airport_name
        WHERE 1=1
    """
    params = []
    
    if request.method == 'POST':
        

        if source:
            # Check if source is a valid airport or city, and build the query accordingly
            query += """
                AND (
                    flight.departure_airport LIKE %s
                    OR flight.departure_airport IN (
                        SELECT airport_name FROM airport WHERE airport_city LIKE %s
                    )
                )
            """
            params.extend([f"%{source}%", f"%{source}%"])

        if destination:
            # Check if destination is a valid airport or city, and build the query accordingly
            query += """
                AND (
                    flight.arrival_airport LIKE %s
                    OR flight.arrival_airport IN (
                        SELECT airport_name FROM airport WHERE airport_city LIKE %s
                    )
                )
            """
            params.extend([f"%{destination}%", f"%{destination}%"])
        if airline_name:
            query += """
                AND flight.airline_name = %s
            """
            params.append(airline_name)
        if num:
            # Check if destination is a valid airport or city, and build the query accordingly
            # print(type(num))
            query += """
                AND flight.flight_num = %s
            """

            params.append(num)
    else:
        # today = datetime.today()
        try:
            today = Config.DEBUG_DATE
        except:
            today = datetime.today()
        six_months_ago = today + relativedelta(months=12)
        early_dep_date = today.strftime('%Y-%m-%d')
        late_arr_date = six_months_ago.strftime('%Y-%m-%d')

    if early_dep_date:
        query += " AND DATE(flight.departure_time) >= %s"
        params.append(early_dep_date)
    if late_dep_date:
        query += " AND DATE(flight.departure_time) <= %s"
        params.append(late_dep_date)
    if early_arr_date:
        query += " AND DATE(flight.arrival_time) >= %s"
        params.append(early_arr_date)
    if late_arr_date:
        query += " AND DATE(flight.arrival_time) <= %s"
        params.append(late_arr_date)




    query += " ORDER BY flight.departure_time"

    cursor.execute(query, tuple(params))
    results = cursor.fetchall()

    cursor.close()

    back_url = '/'
    if 'user_type' in session:
        user_type = session['user_type']
        if 'email' in session:
            back_url = url_for(f'home_{user_type}', email=session['email'])
        else:
            back_url = url_for('hello')  # fallback
    print(query)
    return render_template('search_flights.html', results=results, back_url=back_url,
                       source=source, destination=destination, num =num ,airline_name=airline_name,
                       early_dep_date=early_dep_date, late_dep_date=late_dep_date,
                       early_arr_date=early_arr_date, late_arr_date=late_arr_date)

@app.route('/personal_search/<email>', methods=['GET', 'POST'])
def personal_search(email):
    if  session.get('email',None)!=email and session.get('username',None)!=email:
        error=f'You are not this customer. Please correctly login this home page.'
        return render_template('login.html', error = error)

    cursor = conn.cursor(dictionary=True)
    results = []
    source = destination = date = ''
    user_type = session['user_type']
    
    # if user_type == 'customer':
    #     table_name = 'customer'
    # elif user_type == 'agent':
    #     table_name = 'booking_agent'
    # else:
    #     table_name = 'airline_staff'

    source = request.form.get('source', '').strip()
    destination = request.form.get('destination', '').strip()
    early_dep_date = request.form.get('early_dep_date', '').strip()
    late_dep_date = request.form.get('late_dep_date', '').strip()
    early_arr_date = request.form.get('early_arr_date', '').strip()
    late_arr_date = request.form.get('late_arr_date', '').strip()
    
    cid = request.form.get('cid', '').strip()
    num=request.form.get('num','').strip()
    if num:
        num=int(num)
    airline_name = request.form.get('airline_name', '').strip()
    if request.form.get('clear') == '1':
        airline_name = cid = source = destination = early_dep_date = late_dep_date = early_arr_date = late_arr_date = ''
        num = 0
    
    try:
        today = Config.DEBUG_DATE
    except:
        today = datetime.today()

    query = f"""
        SELECT  flight.*,
                dep.airport_city AS dep_city, dep.airport_name AS dep_name,
                arr.airport_city AS arr_city, arr.airport_name AS arr_name,
                c.name AS customer_name, c.email AS customer_email, p.purchase_date AS purchase_date
        FROM flight
        JOIN airport AS dep ON flight.departure_airport = dep.airport_name
        JOIN airport AS arr ON flight.arrival_airport = arr.airport_name
        JOIN ticket AS t ON t.flight_num = flight.flight_num AND t.airline_name = flight.airline_name
        JOIN purchases p ON t.ticket_id = p.ticket_id
        JOIN customer c ON p.customer_email = c.email
    """
    params = [email]
    fparams = [email]
    
    if user_type == 'customer':

        query += f"""
                where c.email = %s
            """

    elif user_type == 'agent':
        query += f"""
                JOIN booking_agent a ON a.booking_agent_id = p.booking_agent_id
                where a.email = %s
            """
    else:
        query += f"""
                JOIN airline_staff s ON s.airline_name = flight.airline_name
                where s.username = %s
            """
        fquery = """
            SELECT  flight.*,
                    dep.airport_city AS dep_city, dep.airport_name AS dep_name,
                    arr.airport_city AS arr_city, arr.airport_name AS arr_name
            FROM flight
            JOIN airport AS dep ON flight.departure_airport = dep.airport_name
            JOIN airport AS arr ON flight.arrival_airport = arr.airport_name
            JOIN airline_staff s ON s.airline_name = flight.airline_name
            where s.username = %s
        """
        # fparams=[email]
    
    condition = ''

    if request.method == 'POST':
        
        if source:
            # Check if source is a valid airport or city, and build the query accordingly
            condition += """
                AND (
                    flight.departure_airport LIKE %s
                    OR flight.departure_airport IN (
                        SELECT airport_name FROM airport WHERE airport_city LIKE %s
                    )
                )
            """

            params.extend([f"%{source}%", f"%{source}%"])

        if destination:
            # Check if destination is a valid airport or city, and build the query accordingly
            condition += """
                AND (
                    flight.arrival_airport LIKE %s
                    OR flight.arrival_airport IN (
                        SELECT airport_name FROM airport WHERE airport_city LIKE %s
                    )
                )
            """

            params.extend([f"%{destination}%", f"%{destination}%"])
        
        if airline_name:
            condition += """
                AND flight.airline_name = %s
            """
            params.append(airline_name)
        if num:
            # Check if destination is a valid airport or city, and build the query accordingly
            # print(type(num))
            condition += """
                AND flight.flight_num = %s
            """

            params.append(num)
        fparams=params.copy()
        if cid:
            # Check if destination is a valid airport or city, and build the query accordingly
            query += """
                AND (
                    c.email LIKE %s
                    OR c.name LIKE %s
                )
            """

            params.extend([f"%{cid}%", f"%{cid}%"])
    else:
        early_dep_date = today - relativedelta(months=1)
        early_dep_date = early_dep_date.strftime('%Y-%m-%d')
        late_dep_date = today + relativedelta(months=1)
        late_dep_date = late_dep_date.strftime('%Y-%m-%d')

   

    if early_dep_date:
        condition += " AND DATE(flight.departure_time) >= %s"
        params.append(early_dep_date)
        fparams.append(early_dep_date)
    # elif user_type == 'staff':
        
    #     condition += " AND DATE(flight.departure_time) >= %s"
    #     params.append(early_dep_date)
    #     fparams.append(early_dep_date)

    if late_dep_date:
        condition += " AND DATE(flight.departure_time) <= %s"
        params.append(late_dep_date)
        fparams.append(late_dep_date)
    # elif user_type == 'staff':
    #     late_dep_date = today + relativedelta(months=1)
    #     late_dep_date = late_dep_date.strftime('%Y-%m-%d')
    #     condition += " AND DATE(flight.departure_time) <= %s"
    #     params.append(late_dep_date)
    #     fparams.append(late_dep_date)

    if early_arr_date:
        condition  += " AND DATE(flight.arrival_time) >= %s"
        params.append(early_arr_date)
        fparams.append(early_arr_date)
    if late_arr_date:
        condition += " AND DATE(flight.arrival_time) <= %s"
        params.append(late_arr_date)
        fparams.append(late_arr_date)
    
    # 
    # six_months_ago = today + relativedelta(months=12)
    

    # late_arr_date = six_months_ago.strftime('%Y-%m-%d')

    query+=condition
    # today = datetime.today().strftime('%Y-%m-%d %H:%M:%S')
    
    today=today.strftime('%Y-%m-%d %H:%M:%S')
    future = query + " AND flight.departure_time >= %s"
    past = query + " AND flight.departure_time < %s"
    params.append(today)
    fparams.append(today)

    future += " ORDER BY flight.departure_time"
    past += " ORDER BY flight.departure_time DESC"

    cursor.execute(future, tuple(params))
    future_results = cursor.fetchall()
    cursor.execute(past, tuple(params))
    past_results = cursor.fetchall()
    # print(params,fparams)
    # print(len(params),len(fparams))
    if user_type == 'staff':
        fquery+=condition
        f_future = fquery + " AND flight.departure_time >= %s" +" ORDER BY flight.departure_time"
        f_past = fquery + " AND flight.departure_time < %s" +" ORDER BY flight.departure_time DESC"


        # print(f_future)

        cursor.execute(f_future, tuple(fparams))
        f_future_results = cursor.fetchall()
        cursor.execute(f_past, tuple(fparams))
        f_past_results = cursor.fetchall()

    cursor.close()

    back_url = '/'
    if 'user_type' in session:
        user_type = session['user_type']
        if 'email' in session:
            back_url = url_for(f'home_{user_type}', email=session['email'])
        else:
            back_url = url_for('staffHome')  # fallback

    if user_type == 'customer':
        return render_template('personal_search_customer.html', email=email , back_url=back_url, user_type=user_type,
                            future_results=future_results, past_results=past_results,   
                            source=source, destination=destination, num=num, airline_name = airline_name,
                            early_dep_date=early_dep_date, late_dep_date=late_dep_date,
                            early_arr_date=early_arr_date, late_arr_date=late_arr_date)
    elif user_type == 'agent':
        return render_template('personal_search_agent.html', email=email , back_url=back_url, user_type=user_type,
                            future_results=future_results, past_results=past_results,   
                            source=source, destination=destination, num=num, cid=cid, airline_name = airline_name,
                            early_dep_date=early_dep_date, late_dep_date=late_dep_date,
                            early_arr_date=early_arr_date, late_arr_date=late_arr_date)
    else:
        return render_template('personal_search_staff.html', email=email , back_url=back_url, user_type=user_type,
                            future_results=future_results, past_results=past_results,  
                            f_future_results=f_future_results, f_past_results=f_past_results,  
                            source=source, destination=destination, num=num, cid=cid, airline_name = airline_name,
                            early_dep_date=early_dep_date, late_dep_date=late_dep_date,
                            early_arr_date=early_arr_date, late_arr_date=late_arr_date)




@app.route('/purchasePageAgent', methods=['GET', 'POST'])
def purchasePageAgent():
    cursor = conn.cursor(dictionary=True)
    results = []
    search_error = None
    source = destination = date = ''
    user_type=session['user_type']
    if user_type == 'agent':
        agent_email = session.get('email')
        customer_email = None
    else:
        customer_email = session.get('email')
        agent_email = None
    if not (agent_email or customer_email):
        cursor.close()
        return redirect(url_for('/'))

    try:
        # 获取代理所属航空公司（添加缓存机制）
        if user_type == 'customer':
            cursor.execute("""
                SELECT airline_name
                FROM airline
            """)
        else:
            cursor.execute("""
                SELECT airline_name
                FROM booking_agent_work_for
                WHERE email = %s
            """, (agent_email,))
        airlines = [row['airline_name'] for row in cursor.fetchall()]

        if not airlines:
            search_error = "No airlines found for this agent."
            return render_template('purchaseAgent.html', 
                                 searchError=search_error,
                                 results=results)

        # 打印调试信息
        if user_type == 'agent':
            print(f"Agent {agent_email} works for: {airlines}")
        else:
            print(f"Here is Customer {customer_email}")
        
        source = request.form.get('source', '').strip()
        destination = request.form.get('destination', '').strip()
        # date = request.form.get('date', '').strip()
        early_dep_date = request.form.get('early_dep_date', '').strip()
        late_dep_date = request.form.get('late_dep_date', '').strip()
        early_arr_date = request.form.get('early_arr_date', '').strip()
        late_arr_date = request.form.get('late_arr_date', '').strip()

        num=request.form.get('num','').strip()
        if num:
            num=int(num)
        s_airline_name = request.form.get('s_airline_name', '').strip()

        if request.form.get('clear') == '1':
            s_airline_name =source = destination = early_dep_date = late_dep_date = early_arr_date = late_arr_date = ''
            num=0
        if request.method == 'POST':
            

            # 构建基础查询（使用参数化IN子句）
            base_query = """
                SELECT 
                    flight.*,
                    dep.airport_city AS dep_city,
                    dep.airport_name AS dep_name,
                    arr.airport_city AS arr_city,
                    arr.airport_name AS arr_name,
                    a.seats AS total_seats,
                    (SELECT COUNT(*) FROM ticket 
                     WHERE ticket.airline_name = flight.airline_name 
                       AND ticket.flight_num = flight.flight_num) AS sold_seats
                FROM flight
                JOIN airport AS dep ON flight.departure_airport = dep.airport_name
                JOIN airport AS arr ON flight.arrival_airport = arr.airport_name
                JOIN airplane AS a ON flight.airplane_id = a.airplane_id 
                                  AND flight.airline_name = a.airline_name
                WHERE flight.airline_name IN ({})
            """.format(','.join(['%s'] * len(airlines)))

            params = airlines.copy()

            # 添加过滤条件
            filters = []
            if source:
                filters.append("""
                    (flight.departure_airport LIKE %s 
                    OR dep.airport_city LIKE %s)
                """)
                params.extend([f"%{source}%", f"%{source}%"])

            if destination:
                filters.append("""
                    (flight.arrival_airport LIKE %s 
                    OR arr.airport_city LIKE %s)
                """)
                params.extend([f"%{destination}%", f"%{destination}%"])

            if s_airline_name:
                filters.append("""
                    flight.airline_name = %s
                """)
                params.append(s_airline_name)
            if num:
                # Check if destination is a valid airport or city, and build the query accordingly
                # print(type(num))
                filters.append("""
                    flight.flight_num = %s
                """)

                params.append(num)
                
            if early_dep_date:
                filters.append(" DATE(flight.departure_time) >= %s")
                params.append(early_dep_date)
            if late_dep_date:
                filters.append(" DATE(flight.departure_time) <= %s")
                params.append(late_dep_date)
            if early_arr_date:
                filters.append("  DATE(flight.arrival_time) >= %s")
                params.append(early_arr_date)
            if late_arr_date:
                filters.append("DATE(flight.arrival_time) <= %s")
                params.append(late_arr_date)

            if filters:
                base_query += " AND " + " AND ".join(filters)

            # 添加座位检查（使用计算后的字段）
            base_query += """
                HAVING sold_seats < total_seats
                ORDER BY flight.departure_time
            """

            # 打印最终查询语句和参数用于调试
            print("Final Query:", base_query)
            print("Query Parameters:", params)

            cursor.execute(base_query, tuple(params))
            results = cursor.fetchall()

        else:  # GET请求
            # 优化默认查询

            default_query = """
                SELECT 
                    flight.*,
                    dep.airport_city AS dep_city,
                    dep.airport_name AS dep_name,
                    arr.airport_city AS arr_city,
                    arr.airport_name AS arr_name,
                    a.seats AS total_seats,
                    (SELECT COUNT(*) FROM ticket 
                     WHERE ticket.airline_name = flight.airline_name 
                       AND ticket.flight_num = flight.flight_num) AS sold_seats
                FROM flight
                JOIN airport AS dep ON flight.departure_airport = dep.airport_name
                JOIN airport AS arr ON flight.arrival_airport = arr.airport_name
                JOIN airplane AS a ON flight.airplane_id = a.airplane_id 
                                  AND flight.airline_name = a.airline_name
                WHERE flight.airline_name IN ({}) AND flight.departure_time >= NOW()
                HAVING sold_seats < total_seats
                ORDER BY flight.departure_time
                LIMIT 10
            """.format(','.join(['%s'] * len(airlines)))
            try:
                today = Config.DEBUG_DATE
            except:
                today = datetime.today()
            today=today.strftime('%Y-%m-%d')
            early_dep_date = today
            print("Default Query:", default_query)
            print("Default Params:", airlines)

            cursor.execute(default_query, tuple(airlines))
            results = cursor.fetchall()

        # 打印查询结果用于调试
        print(f"Found {len(results)} flights")
        for flight in results:
            print(f"Flight {flight['flight_num']} | Seats: {flight['sold_seats']}/{flight['total_seats']}")

    except mysql.connector.Error as err:
        search_error = f"Database error: {err.msg}"
        print(f"SQL Error: {err}")
    except Exception as e:
        search_error = f"Unexpected error: {str(e)}"
        print(f"Error: {str(e)}")
    finally:
        cursor.close()

    return render_template('purchaseAgent.html',
                            results=results, user_type=user_type,
                            source=source, destination=destination, num=num, s_airline_name = s_airline_name,
                            early_dep_date=early_dep_date, late_dep_date=late_dep_date,
                            early_arr_date=early_arr_date, late_arr_date=late_arr_date,
                            searchError=search_error)

@app.route('/purchaseAgent', methods=['POST'])
def purchaseAgent():
    if 'email' not in session or not (session.get('user_type') == 'agent' or session.get('user_type') == 'customer'  ):
        return redirect(url_for('hello'))

    cursor = None
    try:
        cursor = conn.cursor(dictionary=True)
        customer_email = request.form.get('customer_email', '').strip()
        airline_name = request.form.get('airline_name', '').strip().upper()
        flight_num = request.form.get('flight_num', '').strip()
        user_type=session['user_type']
        if user_type == 'agent':
            agent_email = session['email']
        else:
            agent_email = 'null'


        # 获取预设时间
        # current_date = app.config['DEBUG_DATE'].strftime('%Y-%m-%d %H:%M:%S')
        current_date=get_current_date().strftime('%Y-%m-%d %H:%M:%S')
        # 1. 验证代理权限
        if user_type =='agent':
            cursor.execute("""
                SELECT airline_name 
                FROM booking_agent_work_for 
                WHERE email = %s 
                AND UPPER(airline_name) = %s
            """, (agent_email, airline_name))
            if not cursor.fetchone():
                return render_template('purchaseAgent.html',
                                    purchaseError="航空公司授权验证失败",
                                    results=request.args.get('results', []))

        # 2. 验证客户存在
        cursor.execute("SELECT * FROM customer WHERE email = %s", (customer_email,))
        if not cursor.fetchone():
            return render_template('purchaseAgent.html',
                                 purchaseError="客户不存在，请先注册",
                                 results=request.args.get('results', []))

        # 3. 获取航班信息（修复时间验证）
        cursor.execute("""
            SELECT f.*, a.seats 
            FROM flight f
            JOIN airplane a 
              ON f.airline_name = a.airline_name 
             AND f.airplane_id = a.airplane_id
            WHERE f.airline_name = %s 
              AND f.flight_num = %s
              AND f.departure_time > %s
        """, (airline_name, flight_num, current_date))
        
        flight = cursor.fetchone()
        if not flight:
            return render_template('purchaseAgent.html',
                                 purchaseError="航班不存在或已起飞",
                                 results=request.args.get('results', []))
        # ==================== 4. 检查座位余量 ====================
        cursor.execute("""
            SELECT COUNT(*) AS sold_seats 
            FROM ticket 
            WHERE airline_name = %s 
              AND flight_num = %s
        """, (airline_name, flight_num))
        
        sold_seats = cursor.fetchone()['sold_seats']
        available_seats = flight['seats'] - sold_seats
        
        if available_seats <= 0:
            print(f"[ERROR] 座位已满: {sold_seats}/{flight['seats']}")
            return render_template('purchaseAgent.html',
                                 purchaseError="该航班已无空位",
                                 results=request.args.get('results', []))

        # ==================== 5. 生成唯一票号 ====================
        def generate_ticket_id(cursor):
            """生成一个在 int(11) 范围内的唯一整数票号"""
            import random
            max_int = 2147483647  # int(11) 最大值
            
            while True:
                # 生成随机整数（1到2147483647之间）
                ticket_id = random.randint(1, max_int)
                
                # 检查唯一性
                cursor.execute("SELECT ticket_id FROM ticket WHERE ticket_id = %s", (ticket_id,))
                if not cursor.fetchone():
                    return ticket_id
                
                
        ticket_id = generate_ticket_id(cursor)  # 传入cursor参数
        print(f"Generated Ticket ID: {ticket_id} (Type: {type(ticket_id)})")
        # ==================== 6. 插入票务数据 ====================
        # 插入ticket表
        cursor.execute("""
            INSERT INTO ticket (ticket_id, airline_name, flight_num)
            VALUES (%s, %s, %s)
        """, (ticket_id, airline_name, flight_num))

        # 插入purchases表
        if user_type=='agent':
            cursor.execute("""
                INSERT INTO purchases (ticket_id, customer_email, booking_agent_id, purchase_date)
                SELECT %s, %s, booking_agent_id, CURDATE()
                FROM booking_agent
                WHERE email = %s
            """, (ticket_id, customer_email, agent_email))
        else:
            cursor.execute("""
                INSERT INTO purchases VALUES(%s, %s, NULL, CURDATE())
            """, (ticket_id, customer_email))



        conn.commit()
        print(f"[SUCCESS] 购票成功! 票号: {ticket_id}")
        return render_template('purchaseAgent.html',
                             purchaseSuccess=f"购票成功! 票号: {ticket_id}",
                             results=request.args.get('results', []))

    except mysql.connector.Error as err:
        conn.rollback()
        error_msg = f"数据库错误 ({err.errno}): {err.msg}"
        print(f"[DB ERROR] {error_msg}")
        return render_template('purchaseAgent.html',
                             purchaseError=error_msg,
                             results=request.args.get('results', []))
    
    except Exception as e:
        conn.rollback()
        error_msg = f"系统错误: {str(e)}"
        print(f"[SYSTEM ERROR] {error_msg}")
        return render_template('purchaseAgent.html',
                             purchaseError=error_msg,
                             results=request.args.get('results', []))
    
    finally:
        if cursor: cursor.close()


def _genTix(ticketCountVal, airline_name, flight_num):
    cursor = conn.cursor()
    cand = random.randint(1, 2147483647)
    query = 'SELECT ticket_id FROM ticket'
    cursor.execute(query)
    allTix = cursor.fetchall()
    cursor.close()
    
    while cand in allTix:
        cand = random.randint(1, 2147483647)
    
    # 可以根据需要根据ticketCountVal, airline_name, flight_num来生成唯一ticket_id
    # 这里使用的是一个随机整数，你可以根据实际需求修改
    return cand

# from datetime import datetime, timedelta

@app.route('/agent_commission', methods=['GET', 'POST'])
def agent_commission():
    if 'email' not in session or session.get('user_type') != 'agent':
        return redirect(url_for('login'))
    
    cursor = conn.cursor(dictionary=True)
    agent_id = session.get('booking_agent_id')
    
    # 默认时间范围：过去30天
    default_end = datetime.now()
    default_start = default_end - timedelta(days=30)
    
    # 处理日期范围查询
    if request.method == 'POST':
        start_date = request.form.get('start_date')
        end_date = request.form.get('end_date')
    else:
        start_date = default_start.strftime('%Y-%m-%d')
        end_date = default_end.strftime('%Y-%m-%d')
    
    # 获取佣金数据
    commission_query = """
        SELECT 
            SUM(f.price * 0.1) AS total_commission,
            COUNT(*) AS total_tickets,
            AVG(f.price * 0.1) AS avg_commission
        FROM purchases AS p
        JOIN ticket AS t ON p.ticket_id = t.ticket_id
        JOIN flight AS f ON t.airline_name = f.airline_name AND t.flight_num = f.flight_num
        WHERE p.booking_agent_id = %s
        AND p.purchase_date BETWEEN %s AND %s;


    """
    cursor.execute(commission_query, (agent_id, start_date, end_date))
    commission_data = cursor.fetchone()
    
    # 获取顶级客户数据
    top_customers_tickets = []
    top_customers_commission = []
    
    # 过去6个月购票数
    tickets_query = """
        SELECT c.email, COUNT(*) AS ticket_count 
        FROM purchases p
        JOIN customer c ON p.customer_email = c.email
        WHERE p.booking_agent_id = %s
          AND p.purchase_date >= DATE_SUB(NOW(), INTERVAL 6 MONTH)
        GROUP BY c.email
        ORDER BY ticket_count DESC
        LIMIT 5
    """
    cursor.execute(tickets_query, (agent_id,))
    top_customers_tickets = cursor.fetchall()
    
    # 过去一年佣金
    commission_year_query = """
        SELECT 
            c.email AS customer_email,
            SUM(f.price * 0.1) AS total_commission
        FROM purchases AS p
        JOIN ticket AS t ON p.ticket_id = t.ticket_id
        JOIN customer AS c ON p.customer_email = c.email
        JOIN flight AS f ON t.airline_name = f.airline_name AND t.flight_num = f.flight_num
        WHERE p.booking_agent_id = %s
        AND p.purchase_date >= DATE_SUB(NOW(), INTERVAL 1 YEAR)
        GROUP BY c.email
        ORDER BY total_commission DESC
        LIMIT 5;
    """
    cursor.execute(commission_year_query, (agent_id,))
    top_customers_commission = cursor.fetchall()
    
    cursor.close()
    
    return render_template('agent_home.html',
                         commission_data=commission_data,
                         top_tickets=top_customers_tickets,
                         top_commission=top_customers_commission,
                         start_date=start_date,
                         end_date=end_date)


# from flask import Flask,  redirect
# import mysql.connector

# conn = mysql.connector.connect(
#     host='localhost',
#     user='root',
#     password='',
#     database='airline_system'
# )


#Check that the two dates don't overlap
def validateDates(begintime, endtime):
    begindate = datetime.strptime(begintime, '%Y-%m-%dT%H:%M:%S')
    enddate = datetime.strptime(endtime, '%Y-%m-%dT%H:%M:%S')
    return begindate <= enddate

@app.route('/error')
def errorpage():
    error = request.args.get('error')
    return render_template('error.html', error=error)

def getStaffAirline():
    username = session['username']
    cursor = conn.cursor(dictionary=True)  # 启用字典游标
    query = 'select airline_name from airline_staff where username = %s'
    cursor.execute(query, (username,))  # 确保元组正确传递
    airline = cursor.fetchone()  # 更高效的 fetchone
    cursor.close()

    if airline:  # 如果结果存在
        return airline['airline_name']
    return None  # 没有匹配的结果


#Make sure that the user is actually staff before performing any operations
def authenticateStaff():
    username = ""
    try:
        #could be that there is no user, make sure
        username = session['username']
    except:
        return False
    
    cursor = conn.cursor()
    query = 'select * from airline_staff where username=%s'
    cursor.execute(query, (username,))
    data = cursor.fetchall()
    cursor.close()
    if data:
        return True
    else:
        #Logout before returning error message
        session.pop('username')
        return False

@app.route('/staffHome')
def staffHome():
    if authenticateStaff():
        username = session['username']
        message = request.args.get('message')
        
        return render_template('staff.html', username=username, message=message)
    else:
        error = 'Invalid Credentials'
        return redirect(url_for('errorpage', error=error))
    
@app.route('/staffHome/searchFlights')
def searchFlightsPage():
    if authenticateStaff():
        cursor = conn.cursor(dictionary=True)
        
        airline = getStaffAirline()
        
        query = 'select * from flight where airline_name = %s and ((departure_time between curdate() and date_add(curdate(), interval 30 day)) or (arrival_time between curdate() and date_add(curdate(), interval 30 day)))'
        cursor.execute(query, (airline,))
        data = cursor.fetchall()
        
        cursor.close()
        
        error = request.args.get('error')
        return render_template('searchStaff.html', error=error, results=data)
        # username=session['username']
        # return redirect(url_for(f'/personal_search/{username}'))
    else:
        error = 'Invalid Credentials'
        return redirect(url_for('errorpage', error=error))

# @app.route('/staffHome/searchFlights/city', methods=['POST'])
# def searchFlightsCity():
#     if authenticateStaff():
#         cursor = conn.cursor(dictionary=True)
#         city = request.form['citysearchbox']
#         airline = getStaffAirline()
#         query = 'select * from flight,airport where (airport.airport_name=flight.departure_airport or airport.airport_name=flight.arrival_airport) and airport.airport_city=%s and airline_name=%s'
#         cursor.execute(query, (city, airline,))
#         data = cursor.fetchall()
#         cursor.close()
#         error = None
#         if data:
#             return render_template('searchStaffResults.html', results=data)
#         else:
#             #returns an error message to the html page
#             error = 'No results found'
#             return redirect(url_for('searchFlightsPage', error=error))
#     else:
#         error = 'Invalid Credentials'
#         return redirect(url_for('errorpage', error=error))

# @app.route('/staffHome/searchFlights/airport', methods=['POST'])
# def searchFlightsAirport():
#     if authenticateStaff():
#         cursor = conn.cursor(dictionary=True)
#         airport = request.form['airportsearchbox']
#         airline = getStaffAirline()
#         query = 'select * from flight where (departure_airport = %s or arrival_airport = %s) and airline_name=%s'
#         cursor.execute(query, (airport, airport, airline,))
#         data = cursor.fetchall()
#         cursor.close()
#         error = None
#         if data:
#             return render_template('searchStaffResults.html', results=data)
#         else:
#             #returns an error message to the html page
#             error = 'No results found'
#             return redirect(url_for('searchFlightsPage', error=error))
#     else:
#         error = 'Invalid Credentials'
#         return redirect(url_for('errorpage', error=error))
    
# @app.route('/staffHome/searchFlights/date', methods=['POST'])
# def searchFlightsDate():
#     if authenticateStaff():
#         begintime = request.form['begintime']
#         endtime = request.form['endtime']
        
#         if not validateDates(begintime, endtime):
#             error = 'Invalid date range'
#             return redirect(url_for('searchStaffPage', error=error))
        
#         airline = getStaffAirline()
        
#         cursor = conn.cursor(dictionary=True)
#         query = 'select * from flight where ((departure_time between %s and %s) or (arrival_time between %s and %s)) and airline_name=%s'
#         cursor.execute(query, (begintime, endtime, begintime, endtime, airline,))
#         data = cursor.fetchall()
#         cursor.close()
#         error = None
#         if data:
#             return render_template('searchStaffResults.html', results=data)
#         else:
#             #returns an error message to the html page
#             error = 'No results found'
#             return redirect(url_for('searchStaffPage', error=error))
#     else:
#         error = 'Invalid Credentials'
#         return redirect(url_for('errorpage', error=error))
    
# @app.route('/staffHome/searchFlights/customers', methods=['POST'])
# def searchFlightsCustomer():
#     if authenticateStaff():
#         flightnum = request.form['flightsearchbox']
#         airline = getStaffAirline()
        
#         cursor = conn.cursor(dictionary=True)
#         query = 'select customer_email from purchases natural join ticket where flight_num = %s and airline_name=%s'
#         cursor.execute(query, (flightnum, airline,))
#         data = cursor.fetchall()
#         cursor.close()
#         if data:
#             return render_template('searchStaffResults.html', customerresults=data, flightnum=flightnum)
#         else:
#             #returns an error message to the html page
#             error = 'No results found'
#             return redirect(url_for('searchFlightsPage', error=error))
#     else:
#         error = 'Invalid Credentials'
#         return redirect(url_for('errorpage', error=error))
    
@app.route('/staffHome/createFlight')
def createFlightPage():
    if authenticateStaff():
        airline = getStaffAirline()
        
        cursor = conn.cursor(dictionary=True)
        query = 'select distinct airport_name from airport'
        cursor.execute(query)
        airportdata = cursor.fetchall()
        
        query = 'select distinct airplane_id from airplane where airline_name=%s'
        cursor.execute(query, (airline,))
        airplanedata = cursor.fetchall()
        
        cursor.close()
        
        error = request.args.get('error')
        return render_template('createFlight.html', error=error, airportdata=airportdata, airplanedata=airplanedata)
    else:
        error = 'Invalid Credentials'
        return redirect(url_for('errorpage', error=error))

@app.route('/staffHome/createFlight/Auth', methods=['POST'])
def createFlight():
    if not authenticateStaff():
        error = 'Invalid Credentials'
        return redirect(url_for('errorpage', error=error))
    if not authenticateAdmin():
        error = 'Unauthorized action'
        return redirect(url_for('errorpage', error=error))
    
    username = session['username']
    
    flightnum = request.form['flightnum']
    departport = request.form['departport']
    departtime = request.form['departtime']
    arriveport = request.form['arriveport']
    arrivetime = request.form['arrivetime']
    price = request.form['price']
    status = "Upcoming"
    airplaneid = request.form['airplanenum']
    
    if not validateDates(departtime, arrivetime):
            error = 'Invalid date range'
            return redirect(url_for('createFlightPage', error=error))
    
    airline = getStaffAirline()
    
    #Check that airplane is valid
    cursor = conn.cursor(dictionary=True)
    query = 'select * from airplane where airplane_id = %s'
    cursor.execute(query, (airplaneid,))
    data = cursor.fetchall()
    if not data:
        error = 'Invalid Airplane ID'
        return redirect(url_for('createFlightPage', error=error))
    
    query = 'insert into flight values (%s, %s, %s, %s, %s, %s, %s, %s, %s)'
    cursor.execute(query, (airline, flightnum, departport, departtime, arriveport, arrivetime, price, status, airplaneid,))
    conn.commit()
    cursor.close()
    
    return redirect(url_for('staffHome', message="Operation Successful"))

@app.route('/staffHome/changeFlight')
def changeFlightStatusPage():
    if authenticateStaff():
        error = request.args.get('error')
        return render_template('changeFlight.html', error=error)
    else:
        error = 'Invalid Credentials'
        return redirect(url_for('errorpage', error=error))

@app.route('/staffHome/changeFlight/Auth', methods=['POST'])
def changeFlightStatus():
    if not authenticateStaff():
        error = 'Invalid Credentials'
        return redirect(url_for('errorpage', error=error))

    if not authenticateOperator():
        error = 'Unauthorized action'
        return redirect(url_for('errorpage', error=error))

    username = session['username']
    cursor = conn.cursor()
    flightnum = request.form['flightnum']
    status = request.form['status']
    if not status:
        error = 'Did not select new status'
        return redirect(url_for('changeFlightStatusPage', error=error))
    
    airline = getStaffAirline()
    
    #Check that the flight is from the same airline as the staff
    query = 'select * from flight where flight_num = %s and airline_name = %s'
    cursor.execute(query, (flightnum, airline,))
    data = cursor.fetchall()
    if not data:
        error = 'Incorrect permission - can only change flights from your airline'
        return redirect(url_for('changeFlightStatusPage', error=error))
    
    #Update the specified flight
    query = 'update flight set status=%s where flight_num=%s and airline_name = %s'
    cursor.execute(query, (status, flightnum, airline,))
    conn.commit()
    cursor.close()
    
    return redirect(url_for('staffHome', message="Operation Successful"))
    
@app.route('/staffHome/addAirplane')
def addAirplanePage():
    if authenticateStaff():
        error = request.args.get('error')
        return render_template('addAirplane.html', error=error)
    else:
        error = 'Invalid Credentials'
        return redirect(url_for('errorpage', error=error))

@app.route('/staffHome/addAirplane/confirm', methods=['POST'])
def addAirplane():
    if not authenticateStaff():
        error = 'Invalid Credentials'
        return redirect(url_for('errorpage', error=error))
    if not authenticateAdmin():
        error = 'Unauthorized action'
        return redirect(url_for('errorpage', error=error))
    
    username = session['username']
    
    planeid = request.form['id']
    seats = request.form['seats']
    airline = getStaffAirline()
    
    #Check if planeid is not taken
    cursor = conn.cursor(dictionary=True)
    query = 'select * from airplane where airplane_id = %s'
    cursor.execute(query, (planeid,))
    data = cursor.fetchall()
    
    if data:
        error = "Airplane ID already taken"
        return redirect(url_for('addAirplanePage', error=error))
    
    #Insert the airplane
    query = 'insert into airplane values (%s, %s, %s)'
    cursor.execute(query, (airline, planeid, seats,))
    conn.commit()
    
    #Get a full list of airplanes
    query = 'select * from airplane where airline_name = %s'
    cursor.execute(query, (airline,))
    data = cursor.fetchall()
    cursor.close()
    
    return render_template('addAirplaneConfirm.html', results=data)

@app.route('/staffHome/addAirport')
def addAirportPage():
    if authenticateStaff():
        error = request.args.get('error')
        return render_template('addAirport.html', error=error)
    else:
        error = 'Invalid Credentials'
        return redirect(url_for('errorpage', error=error))

@app.route('/staffHome/addAirport/Auth', methods=['POST'])
def addAirport():
    if not authenticateStaff():
        error = 'Invalid Credentials'
        return redirect(url_for('errorpage', error=error))
    if not authenticateAdmin():
        error = 'Unauthorized action'
        return redirect(url_for('errorpage', error=error))
    username = session['username']
    
    name = request.form['name']
    city = request.form['city']
    
    cursor = conn.cursor()
    query = 'insert into airport values (%s, %s)'
    cursor.execute(query, (name, city,))
    conn.commit()
    cursor.close()
    
    return redirect(url_for('staffHome', message="Operation Successful"))

@app.route('/staffHome/viewAgents')
def viewAgentsPage():
    if authenticateStaff():
        error = request.args.get('error')
        return render_template('viewAgents.html', error=error)
    else:
        error = "Invalid Credentials"
        return redirect(url_for('errorpage', error=error))

@app.route('/staffHome/viewAgents/sales', methods=['POST'])
def viewAgentsSales():
    if authenticateStaff():
        daterange = request.form['range']
        airline = getStaffAirline()
        
        cursor = conn.cursor(dictionary=True)
        query = 'select email,count(ticket_id) as sales from booking_agent natural join purchases natural join ticket where purchase_date >= date_sub(curdate(), interval 1 ' + daterange + ') and airline_name=%s group by email order by sales'
        cursor.execute(query, (airline,))
        data = cursor.fetchall()
        cursor.close()
        
        #Use only the top 5 sellers
        #Python will not break if we try to access a range that extends beyond the end of the array
        return render_template('viewAgentsSales.html', results = data[0:5], date=daterange)
        
    else:
        error = "Invalid Credentials"
        return redirect(url_for('errorpage', error=error))

@app.route('/staffHome/viewAgents/commission')
def viewAgentsCommission():
    if authenticateStaff():
        airline = getStaffAirline()
        
        cursor = conn.cursor(dictionary=True)
        query = 'select email,sum(flight.price)*0.1 as commission from booking_agent natural join purchases natural join ticket natural join flight where purchase_date >= date_sub(curdate(), interval 1 year) and airline_name=%s group by email order by commission'
        cursor.execute(query, (airline,))
        data = cursor.fetchall()
        cursor.close()
        
        #Use only the top 5 sellers
        #Python will not break if we try to access a range that extends beyond the end of the array
        return render_template('viewAgentsCommission.html', results = data[0:5])
    else:
        error = "Invalid Credentials"
        return redirect(url_for('errorpage', error=error))

@app.route('/staffHome/viewCustomers')
def viewCustomersPage():
    if authenticateStaff():
        airline = getStaffAirline()
        
        cursor = conn.cursor(dictionary=True)
        query = 'select customer_email, count(ticket_id) as customerpurchases \
                from purchases natural join ticket \
                where airline_name= %s \
                and purchase_date >= date_sub(curdate(), interval 1 year) group by customer_email \
                having customerpurchases \
                  >= all (select count(ticket_id) \
                  from purchases natural join ticket \
                  where airline_name = %s \
                  and purchase_date >= date_sub(curdate(), interval 1 year) GROUP by customer_email)'
        cursor.execute(query, (airline, airline,))
        data = cursor.fetchall()
        cursor.close()
        
        error = request.args.get('error')
        return render_template('viewCustomers.html', error=error, results=data)
    else:
        error = "Invalid Credentials"
        return redirect(url_for('errorpage', error=error))

@app.route('/staffHome/viewCustomers/results', methods=['POST'])
def viewCustomers():
    if authenticateStaff():
        airline = getStaffAirline()
        customer = request.form['email']
        
        cursor = conn.cursor(dictionary=True)
        query = 'select distinct flight_num from purchases natural join ticket where airline_name = %s and customer_email=%s'
        cursor.execute(query, (airline, customer,))
        data = cursor.fetchall()
        cursor.close()
        
        return render_template('viewCustomersResults.html', results=data, customer=customer)
        
    else:
        error = "Invalid Credentials"
        return redirect(url_for('errorpage', error=error))
    
@app.route('/staffHome/viewReports')
def viewReportsPage():
    if authenticateStaff():
        airline = getStaffAirline()  # Get the airline the staff member works for
        currentmonth = datetime.now().month
        monthtickets = []

        cursor = conn.cursor(dictionary=True)  # Ensure we get dictionary results
        for i in range(0, 12):
            query = '''
                SELECT COUNT(ticket_id) AS sales
                FROM purchases
                NATURAL JOIN ticket
                WHERE YEAR(purchase_date) = YEAR(CURDATE() - INTERVAL %s MONTH)
                  AND MONTH(purchase_date) = MONTH(CURDATE() - INTERVAL %s MONTH)
                  AND airline_name = %s
            '''
            cursor.execute(query, (i, i, airline))
            data = cursor.fetchall()  # This will now return a list of dictionaries

            # Make sure data is not empty before trying to access 'sales'
            if data:
                sales = data[0]['sales']  # Accessing the sales field in the dictionary
            else:
                sales = 0  # Default to 0 if no data is returned

            salemonth = ((currentmonth - (i + 1)) % 12) + 1
            monthtickets.append([sales, salemonth])

        cursor.close()

        return render_template('viewReports.html', results=monthtickets)
    else:
        error = "Invalid Credentials"
        return redirect(url_for('errorpage', error=error))

        
@app.route('/staffHome/viewReports/dates', methods=['POST'])
def viewReportsDates():
    if authenticateStaff():
        airline = getStaffAirline()
        begintime = request.form['begintime']
        endtime = request.form['endtime']
        
        if not validateDates(begintime, endtime):
            error = 'Invalid date range'
            return redirect(url_for('viewReportsPage', error=error))
        
        cursor = conn.cursor(dictionary=True)
        query = '''
            SELECT COUNT(ticket_id) AS sales 
            FROM purchases 
            NATURAL JOIN ticket 
            WHERE airline_name = %s 
            AND purchase_date BETWEEN %s AND %s
        '''
        cursor.execute(query, (airline, begintime, endtime))
        data = cursor.fetchall()
        cursor.close()

        # Accessing the sales count using the dictionary key
        sales = data[0]['sales'] if data else 0  # Handle the case where data might be empty
        
        return render_template('viewReportsDate.html', sales=sales, begintime=begintime, endtime=endtime)
    else:
        error = "Invalid Credentials"
        return redirect(url_for('errorpage', error=error))


    
@app.route('/staffHome/viewReports/past', methods=['POST'])
def viewReportsPast():
    if authenticateStaff():
        airline = getStaffAirline()
        daterange = request.form['range']  # 'month' or 'year'
        
        # Ensure daterange is valid
        if daterange == 'month':
            interval_query = "INTERVAL 1 MONTH"
        elif daterange == 'year':
            interval_query = "INTERVAL 1 YEAR"
        else:
            error = "Invalid date range selected"
            return redirect(url_for('viewReportsPage', error=error))

        cursor = conn.cursor(dictionary=True)
        query = f'''
            SELECT COUNT(ticket_id) AS sales 
            FROM purchases 
            NATURAL JOIN ticket 
            WHERE airline_name = %s 
            AND purchase_date >= DATE_SUB(CURDATE(), {interval_query})
        '''
        cursor.execute(query, (airline,))
        data = cursor.fetchall()
        cursor.close()

        # Check the query result and access the sales value
        sales = data[0]['sales'] if data else 0  # Safely handle empty results
        
        return render_template('viewReportsPast.html', sales=sales, datetime=daterange)
    else:
        error = "Invalid Credentials"
        return redirect(url_for('errorpage', error=error))


@app.route('/staffHome/revenueComparison')
def revenueComparison():
    if not authenticateStaff():
        error = 'Invalid Credentials'
        return redirect(url_for('errorpage', error=error))
    
    airline = getStaffAirline()
    cursor = conn.cursor(dictionary=True)

    # Revenue from direct sales
    queryDirect = '''
        SELECT 
            SUM(f.price) AS direct_revenue
        FROM ticket t
        JOIN purchases p ON t.ticket_id = p.ticket_id
        JOIN flight f ON t.airline_name = f.airline_name AND t.flight_num = f.flight_num
        WHERE p.booking_agent_id IS NULL
        AND t.airline_name = %s
        AND p.purchase_date BETWEEN DATE_SUB(CURDATE(), INTERVAL 1 YEAR) AND CURDATE();

    '''
    cursor.execute(queryDirect, (airline,))
    direct_revenue = cursor.fetchone()['direct_revenue'] or 0

    # Revenue from indirect sales
    queryIndirect = '''
        SELECT 
            SUM(f.price) AS indirect_revenue
        FROM ticket t
        JOIN purchases p ON t.ticket_id = p.ticket_id
        JOIN flight f ON t.airline_name = f.airline_name AND t.flight_num = f.flight_num
        WHERE p.booking_agent_id IS NOT NULL
        AND t.airline_name = %s
        AND p.purchase_date BETWEEN DATE_SUB(CURDATE(), INTERVAL 1 YEAR) AND CURDATE();

    '''
    cursor.execute(queryIndirect, (airline,))
    indirect_revenue = cursor.fetchone()['indirect_revenue'] or 0

    cursor.close()

    return render_template('revenueComparison.html', direct=direct_revenue, indirect=indirect_revenue)

@app.route('/staffHome/topDestinations')
def topDestinations():
    cursor = conn.cursor(dictionary=True)

    # Query for last 3 months
    query_last_3_months = '''
        SELECT f.arrival_airport, COUNT(*) AS total_tickets
        FROM ticket t
        JOIN flight f ON t.flight_num = f.flight_num
        WHERE f.arrival_time BETWEEN DATE_SUB(CURDATE(), INTERVAL 3 MONTH) AND CURDATE()
        GROUP BY f.arrival_airport
        ORDER BY total_tickets DESC
        LIMIT 3;
    '''
    cursor.execute(query_last_3_months)
    top_3_months = cursor.fetchall()

    # Query for last year
    query_last_year = '''
        SELECT f.arrival_airport, COUNT(*) AS total_tickets
        FROM ticket t
        JOIN flight f ON t.flight_num = f.flight_num
        WHERE f.arrival_time BETWEEN DATE_SUB(CURDATE(), INTERVAL 1 YEAR) AND CURDATE()
        GROUP BY f.arrival_airport
        ORDER BY total_tickets DESC
        LIMIT 3;
    '''
    cursor.execute(query_last_year)
    top_year = cursor.fetchall()

    cursor.close()

    return render_template('topDestinations.html', top_3_months=top_3_months, top_year=top_year)


@app.route('/permissionDenied')
def permissionDenied():
    error = request.args.get('error', 'You do not have permission to access this page.')
    return render_template('permissionDenied.html', error=error)


def authenticateAdmin():
    username = session.get('username')
    if not username:
        return False

    cursor = conn.cursor(dictionary=True)

    # Check if the user has "Admin" permission
    query = '''
        SELECT permission_type
        FROM permission
        WHERE username = %s AND permission_type = 'Admin'
    '''
    cursor.execute(query, (username,))
    permission = cursor.fetchone()
    cursor.close()

    if permission:
        return True
    return False

@app.route('/staffHome/grantPermission', methods=['GET', 'POST'])
def grantPermission():
    if not authenticateAdmin():
        error = 'Unauthorized action'
        return redirect(url_for('errorpage', error=error))

    airline = getStaffAirline()
    if request.method == 'POST':
        staff_username = request.form['staff_username']
        permission = request.form['permission']
        
        cursor = conn.cursor()
        query = 'INSERT INTO permission (username, permission_type) VALUES (%s, %s)'
        cursor.execute(query, (staff_username, permission))
        conn.commit()
        cursor.close()

        return redirect(url_for('staffHome', message='Permission granted successfully'))
    
    return render_template('grantPermission.html')

@app.route('/staffHome/addBookingAgent', methods=['GET', 'POST'])
def addBookingAgent():
    if not authenticateAdmin():
        error = 'Unauthorized action'
        return redirect(url_for('errorpage', error=error))

    airline = getStaffAirline()
    if request.method == 'POST':
        agent_email = request.form['agent_email']
        
        cursor = conn.cursor()
        query = 'INSERT INTO booking_agent_work_for (email, airline_name) VALUES (%s, %s)'
        cursor.execute(query, (agent_email, airline))
        conn.commit()
        cursor.close()

        return redirect(url_for('staffHome', message='Booking Agent added successfully'))
    
    return render_template('addBookingAgent.html')

def authenticateOperator():
    username = session.get('username')
    if not username:
        return False

    cursor = conn.cursor(dictionary=True)

    # Check if the user has "Operator" permission
    query = '''
        SELECT permission_type
        FROM permission
        WHERE username = %s AND permission_type = 'Operator'
    '''
    cursor.execute(query, (username,))
    permission = cursor.fetchone()
    cursor.close()

    if permission:
        return True
    return False



@app.route('/logout')
def logout():
    try:
        session.pop('email')
    except KeyError:
        session.pop('username')
    # session.pop('password')
    return redirect('/')




if __name__ == "__main__":
	app.run('127.0.0.1', 5000, debug = True)


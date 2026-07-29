import sqlite3
import datetime
import os

async def db_start()->None:
    global db,cur

    os.makedirs("databases", exist_ok=True)
    db = sqlite3.connect("databases/cds_chart.db")
    cur = db.cursor()

    cur.execute("PRAGMA journal_mode=WAL;")
    cur.execute("PRAGMA busy_timeout=5000;")
    
    if db:
        print('Подключение к базе данных...')
        print('База данных подключена')
    else:
        print('Не удалось подключится к базе данных')


    cur.execute("""CREATE TABLE IF NOT EXISTS profile(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id CHAR(9),
            name TEXT NOT NULL,
            surname TEXT NOT NULL,
            place varchar(11) NOT NULL,
            grant CHAR(1) DEFAULT 0
            )
            """)
    
    cur.execute("""CREATE TABLE IF NOT EXISTS request(
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                iniciator_id CHAR(9) ,
                executor_id CHAR(9),
                status integer,
                rdate DATE,
                first_day DATE,
                first_time CHAR(4),
                second_day DATE,
                second_time CHAR(4),
                comment varchar(255),
                FOREIGN KEY (iniciator_id) 
                REFERENCES profile(id)
                ON UPDATE CASCADE
                ON DELETE CASCADE
                FOREIGN KEY (executor_id) 
                REFERENCES profile(id)
                ON UPDATE CASCADE
                ON DELETE CASCADE
                FOREIGN KEY (status) 
                REFERENCES status(id)
                ON UPDATE CASCADE
                ON DELETE CASCADE,
                UNIQUE(iniciator_id,executor_id,first_day,second_day)
                )
                """)    
    
    
    cur.execute("""CREATE TABLE IF NOT EXISTS status (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            status varchar(20) NOT NULL
            )
            """)
    
    
    cur.execute("""CREATE TABLE IF NOT EXISTS shedule (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id char(9) NOT NULL,
            date DATE,
            time char(4) NOT NULL,
            FOREIGN KEY (user_id) 
            REFERENCES profile(id)
            UNIQUE (user_id,date) 
            )
            """)
    
    cur.execute("""CREATE TABLE IF NOT EXISTS tasks(
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                iniciator_id char(10) NOT NULL,
                executor_id char(10),
                text TEXT NOT NULL,
                status char(1),
                date_of_create DATETIME NOT NULL,
                date_of_expire DATETIME NOT NULL,
                date_of_completion DATETIME,
                FOREIGN KEY (iniciator_id)  
                REFERENCES profile(id)
                ON UPDATE CASCADE
                ON DELETE CASCADE
                FOREIGN KEY (executor_id) 
                REFERENCES profile(id)
                ON UPDATE CASCADE
                ON DELETE CASCADE
                )
                """)

    db.commit()

async def change_name_employee(user_id,name):
    """
    Меняет имя сотрудника 
    """

    cur.execute("""
                UPDATE profile
                set name = ?
                WHERE user_id = ?
                """,
                (name,user_id,)
                )
    
    db.commit()
    
async def change_surname_employee(user_id,surname):
    """
    Меняет фамилию сотрудника 
    """

    cur.execute("""
                UPDATE profile
                set surname = ?
                WHERE user_id = ?
                """,
                (surname,user_id,)
                )
    
    db.commit()

async def change_tg_id_employee(new_user_id,user_id):
    """
    Меняет Telegram ID сотрудника 
    """

    cur.execute("""
                UPDATE profile
                set user_id = ?
                WHERE user_id = ?
                """,
                (new_user_id,user_id,)
                )

    db.commit()

async def change_grant_employee(user_id):
    """
    Меняет Роль сотрудника на другую

    Пример: 
    grant before = Сотрудник, grant after Администратор
    """


    old_grant = cur.execute("""
                SELECT grant
                FROM profile
                WHERE user_id = ?
                """,
                (user_id,)).fetchone()
    
    new_grant = 1 if old_grant[0] == '0' else 0
    

    cur.execute("""
                UPDATE profile
                set grant = ? 
                WHERE user_id = ?
                """,
                (new_grant,user_id,)
                )
    
    db.commit()

async def change_place_employee(user_id):
    """
    Меняет площадку сотрудника на другую

    Пример: 
    place before = Самара, place after Владивосток
    place before = Владивосток, place after Самара
    """
    old_place = cur.execute("""
                SELECT place
                FROM profile
                WHERE user_id = ?
                """,
                (user_id,)).fetchone()
    
    new_place = 'Самара' if old_place[0] == 'Владивосток' else 'Владивосток'

    cur.execute("""
                UPDATE profile
                set place = ? 
                WHERE user_id = ?
                """,
                (new_place,user_id,)
                )
    db.commit()


async def change_chart_employeers(request_id):
    request = cur.execute("""
                       SELECT * 
                       FROM request 
                       WHERE id = ?""",
                       (request_id,)
                       ).fetchone()
    cur.execute("UPDATE shedule SET date = ?,time = ? WHERE user_id = ? and date = ?",(request[7],request[8],request[1],request[5]))
    cur.execute("UPDATE shedule SET date = ?, time = ? WHERE user_id = ? and date = ?",(request[5],request[6],request[2],request[7]))
    db.commit()

async def add_chart_employee(user_id,month,day,time,year):
    cur_date = datetime.datetime(int(year),int(month),int(day)).strftime('%Y-%m-%d') 
    cur.execute("INSERT INTO shedule(user_id,date,time) VALUES(?,?,?)",(user_id,cur_date,time,))
    db.commit()

async def update_chart_employee(user_id,month,day,time,year):
    """
    Меняет тип дня
    """
    cur_date = datetime.datetime(int(year),int(month),int(day)).strftime('%Y-%m-%d') 
    cur.execute("UPDATE shedule SET time = ? WHERE user_id = ? and date = ?",(time,user_id,cur_date,))
    db.commit()

async def check_chart_day(user_id,year,month,day):
    cur_date = datetime.datetime(int(year),int(month),int(day)).strftime('%Y-%m-%d') 
    return cur.execute("""SELECT id
                FROM shedule
                WHERE user_id = ? and date = ?
                """,
                (user_id,cur_date)
                ).fetchone()

async def delete_chart_month(month:str):
    if len(month) == 1:
        month = "0"+month
    cur.execute("""DELETE FROM shedule WHERE strftime('%m', date) = ?""",(month,))
    db.commit()


async def delete_chart_day_employee(user_id,year,month,day):
    cur_date = datetime.datetime(int(year),int(month),int(day)).strftime('%Y-%m-%d') 
    cur.execute("""
                DELETE from shedule 
                WHERE user_id = ? and date = ?
                """,
                (user_id,cur_date,)
                )   
    db.commit() 


async def get_chart_employee_day(user_id,day,month = datetime.date.today().month,year = datetime.date.today().year):
    cur_date = datetime.date(year=int(year),month=int(month),day=int(day)).strftime('%Y-%m-%d')
    return cur.execute("""
                       SELECT strftime('%d.%m', date),time
                       from shedule 
                       WHERE user_id = ?
                       and date = ?
                       ORDER BY date 
                       """,
                       (user_id,cur_date)
                       ).fetchone() 


async def get_chart_employee_samara_on_day(date):
    return cur.execute("""
                       SELECT shedule.user_id,name || " " || surname,time
                       from shedule JOIN profile 
                       ON shedule.user_id = profile.user_id
                       where date = ? and place = 'Самара' and time in ('День','8Ден')
                       """,
                       (date,)
                       ).fetchall() 

async def get_chart_employee_samara_on_night(date):
    return cur.execute("""
                       SELECT shedule.user_id,name || " " || surname,time
                        from shedule JOIN profile 
                        ON shedule.user_id = profile.user_id
                        where date = ? and place = 'Самара' and time = 'Ночь'
                       """,
                       (date,)
                       ).fetchall() 

async def get_chart_employee_vladivostok_on_day(date):
    return cur.execute("""
                       SELECT shedule.user_id,name || " " || surname,time
                        from shedule JOIN profile 
                        ON shedule.user_id = profile.user_id
                        where date = ? and place = 'Владивосток' and time in ('День','8Ден')
                       """,
                       (date,)
                       ).fetchall() 

async def get_chart_employee_vladivostok_on_night(date):
    return cur.execute("""
                       SELECT shedule.user_id,name || " " || surname,time
                        from shedule JOIN profile 
                        ON shedule.user_id = profile.user_id
                        where date = ? and place = 'Владивосток' and time = 'Ночь'
                       """,
                       (date,)
                       ).fetchall() 


async def get_chart_employee(user_id,month,year = str(datetime.date.today().year)):
    if len(month) == 1:
        month = "0"+month
    return cur.execute("""
                       SELECT strftime('%d.%m', date),time
                       from shedule 
                       WHERE user_id = ?
                       and  strftime('%Y.%m', date) like ?
                       ORDER BY date 
                       """,
                       (user_id,year+'.'+month+'%',)
                       ).fetchall() 

async def get_chart_day_samara():
    # grant = 1 - временное решние, потому что меня в таком случае не показывает
    return cur.execute("""
                       SELECT p.name || ' ' || p.surname,s.time
                       from shedule s
                       JOIN profile p 
                       ON p.user_id = s.user_id
                       WHERE date = strftime('%Y-%m-%d', date('now','3 hours')) and p.place = 'Самара'
                       and grant in (0,1) and time in ('День','8Ден')
                       ORDER BY s.time
                       """,
                       ).fetchall() 

async def get_chart_day_tomorrow_samara():
    # grant = 1 - временное решние, потому что меня в таком случае не показывает
    return cur.execute("""
                       SELECT p.name || ' ' || p.surname,s.time
                       from shedule s
                       JOIN profile p 
                       ON p.user_id = s.user_id
                       WHERE date = strftime('%Y-%m-%d', date('now','1 day','3 hours')) and p.place = 'Самара'
                       and grant in (0,1) and time in ('День','8Ден')
                       ORDER BY s.time
                       """,
                       ).fetchall() 

async def get_chart_night_samara():
    # grant = 1 - временное решние, потому что меня в таком случае не показывает
    return cur.execute("""
                       SELECT p.name || ' ' || p.surname,s.time
                       from shedule s
                       JOIN profile p 
                       ON p.user_id = s.user_id
                       WHERE date = strftime('%Y-%m-%d', date('now','3 hours')) and p.place = 'Самара'
                       and grant in (0,1) and time = 'Ночь'
                       ORDER BY s.time
                       """,
                       ).fetchall()
 
async def get_chart_night_yesterday_samara():
    # grant = 1 - временное решние, потому что меня в таком случае не показывает
    return cur.execute("""
                       SELECT p.name || ' ' || p.surname,s.time
                       from shedule s
                       JOIN profile p 
                       ON p.user_id = s.user_id
                       WHERE date = strftime('%Y-%m-%d', date('now','-1 day','3 hours')) and p.place = 'Самара'
                       and grant in (0,1) and time = 'Ночь'
                       ORDER BY s.time
                       """,
                       ).fetchall() 


async def get_chart_day_vladivostok():
    return cur.execute("""
                       SELECT p.name || ' ' || p.surname,s.time
                       from shedule s
                       JOIN profile p 
                       ON p.user_id = s.user_id
                       WHERE date = strftime('%Y-%m-%d', date('now','3 hours')) and p.place = 'Владивосток'
                       and grant == 0 and time in ('День','8Ден')
                       ORDER BY s.time
                       """,
                       ).fetchall()

async def get_chart_day_tomorrow_vladivostok():
    return cur.execute("""
                       SELECT p.name || ' ' || p.surname,s.time
                       from shedule s
                       JOIN profile p 
                       ON p.user_id = s.user_id
                       WHERE date = strftime('%Y-%m-%d', date('now','1 day','3 hours')) and p.place = 'Владивосток'
                       and grant == 0 and time in ('День','8Ден')
                       ORDER BY s.time
                       """,
                       ).fetchall()

async def get_chart_night_vladivostok():
    return cur.execute("""
                       SELECT p.name || ' ' || p.surname,s.time
                       from shedule s
                       JOIN profile p 
                       ON p.user_id = s.user_id
                       WHERE date = strftime('%Y-%m-%d', date('now','3 hours')) and p.place = 'Владивосток'
                       and grant == 0 and time = 'Ночь'
                       ORDER BY s.time
                       """,
                       ).fetchall() 


async def get_chart_night_yesterday_vladivostok():
    return cur.execute("""
                       SELECT p.name || ' ' || p.surname,s.time
                       from shedule s
                       JOIN profile p 
                       ON p.user_id = s.user_id
                       WHERE date = strftime('%Y-%m-%d', date('now','-1 day','3 hours')) and p.place = 'Владивосток'
                       and grant == 0 and time = 'Ночь'
                       ORDER BY s.time
                       """,
                       ).fetchall() 

#Создание пользователя
async def create_profile(user_id,name,surname,place):
    user = cur.execute("SELECT user_id FROM profile WHERE user_id = ?",(user_id,)).fetchone()
    if not user:
        #По умолчанию у всех статус обычного пользователя,потом ручками сделать
        cur.execute("INSERT INTO profile(user_id,name,surname,place,grant) VALUES(?,?,?,?,?)",(user_id,name,surname,place,'0'))
        db.commit()

#Удаляет пользователя
async def delete_profile(user_id):
    cur.execute("DELETE FROM profile WHERE user_id = ?",(user_id,))
    db.commit()


#Получение id всех сотрудников
async def get_all_profiles_id():
    return cur.execute("SELECT user_id FROM profile").fetchall()

#Получить данные сотрудника
async def get_profile(user_id):
    user = cur.execute("SELECT name  || ' ' || surname as name,grant,place FROM profile WHERE user_id = ?",(user_id,)).fetchone()
    return user

#Получить список модераторов
async def get_moderators():
    return cur.execute("SELECT user_id,name  || ' ' || surname  as name FROM profile WHERE grant = 1").fetchall()

#Получить id модераторов
async def get_moderators_id():
    return cur.execute("SELECT user_id FROM profile WHERE grant = 1").fetchall()

#Получить список сотрудников
async def get_employeers_without_anna_and_sasha():
    employeers = cur.execute("SELECT user_id ,name  || ' ' || surname as name FROM profile WHERE surname not LIKE '%Комарова%' or surname not LIKE '%Израйлев%' or surname not LIKE '%админ%' ").fetchall()
    return employeers

#Получить id сотрудников
async def get_employeers_id():
    employeers = cur.execute("SELECT user_id FROM profile WHERE grant = 0 or id = 1").fetchall()
    return employeers

#Получить список сотрудников Cамары
async def get_employeers_samara():
    employeers = cur.execute("SELECT user_id,name  || ' ' || surname as name FROM profile where place = 'Самара' ").fetchall()
    return employeers

#Получить список сотрудников Cамары
async def get_employeers_without_admin_samara():
    employeers = cur.execute("SELECT user_id,name  || ' ' || surname as name FROM profile where place = 'Самара' and grant = 0").fetchall()
    return employeers


#Получить список сотрудников Владивостока
async def get_employeers_vladivostok():
    employeers = cur.execute("SELECT user_id,name  || ' ' || surname as name FROM profile where place = 'Владивосток'").fetchall()
    return employeers

async def get_employeers_without_admin_vladivostok():
    employeers = cur.execute("SELECT user_id,name  || ' ' || surname as name FROM profile where place = 'Владивосток' and grant = 0").fetchall()
    return employeers

#Получить список сотрудников(кроме себя)
async def get_employeers_except_you(user_id:str,place:str):
    employeers = cur.execute("SELECT user_id,name  || ' ' || surname as name FROM profile WHERE user_id not in (?) and place = ? and grant = 0 ",(user_id,place)).fetchall()
    return employeers

#Создать запрос
async def create_request(iniciator_id,executor_id,first_day,first_time,second_day,second_time,comment = ""):
    if len(first_day) == 1:
        first_day = "0" + first_day
    if len(second_day) == 1:
        second_day = "0" + second_day
    first_date = datetime.date.today().strftime('%Y-%m')+"-"+str(first_day)
    second_date = datetime.date.today().strftime('%Y-%m')+"-"+str(second_day)
    cur.execute("""INSERT INTO request(iniciator_id,executor_id,status,rdate,first_day,first_time,second_day,second_time,comment) VALUES(?,?,?,date('now','4 hours'),?,?,?,?,?)""",
                (iniciator_id,executor_id,0,first_date,first_time,second_date,second_time,comment,))
    db.commit()

#Обновление статуса заявки
async def update_status(req_id,status):
    cur.execute("""
                UPDATE request 
                SET status = ? 
                WHERE id = ?""",
                (status,req_id)
                )
    db.commit()

#Получить список новых запросов(для админа)
async def get_new_requests_admin()->list:
    return cur.execute("""
                        SELECT DISTINCT r.id,p1.name || ' ' || p1.surname AS iniciator,p2.name  || ' ' || p2.surname as executor,strftime('%d',r.first_day),strftime('%d',r.second_day),r.rdate,s.status,r.comment,r.first_time,r.second_time
                        FROM profile p1,profile p2
                        JOIN request r ON p1.user_id = r.iniciator_id
                        JOIN request ON p2.user_id = r.executor_id
                        JOIN status s ON r.status = s.id
                        WHERE r.status = 1
                        ORDER BY r.rdate"""
                       ).fetchall()

#Получить список старых запросов(для админа)
async def get_old_requests_admin()->list:
    return cur.execute("""
                        SELECT DISTINCT r.id,p1.name || ' ' || p1.surname AS iniciator,p2.name  || ' ' || p2.surname as executor,strftime('%d',r.first_day),strftime('%d',r.second_day),r.rdate,s.status,r.comment,r.first_time,r.second_time
                        FROM profile p1,profile p2
                        JOIN request r ON p1.user_id = r.iniciator_id
                        JOIN request ON p2.user_id = r.executor_id
                        JOIN status s ON r.status = s.id
                        WHERE julianday(date('now','3 hours')) - julianday(r.rdate) <= 30 and r.status in (2,3)
                        ORDER BY r.rdate"""
                       ).fetchall()

#Получить запрос
async def get_request(req_id):
    return cur.execute("""
                       SELECT * 
                       FROM request 
                       WHERE id = ?""",
                       (req_id,)
                       ).fetchone()


#Получить список своих запросов(для клиента)
async def get_my_new_requests(user_id)->list:
    return cur.execute("""
                        SELECT DISTINCT r.id,p1.name || ' ' || p1.surname AS iniciator,p2.name  || ' ' || p2.surname as executor,strftime('%d',r.first_day),strftime('%d',r.second_day),r.rdate,s.status,r.executor_id,r.comment,r.first_time,r.second_time
                        FROM profile p1,profile p2
                        JOIN request r ON p1.user_id = r.iniciator_id
                        JOIN request ON p2.user_id = r.executor_id
                        JOIN status s ON r.status = s.id
                        WHERE r.status in (0,1) and r.iniciator_id = ?
                        ORDER BY r.rdate""",
                        (user_id,)
                       ).fetchall()


#Получить список новых запросов клиенту(для клиента)
async def get_new_requests_client(user_id)->list:
    return cur.execute("""
                        SELECT DISTINCT r.id,p1.name || ' ' || p1.surname AS iniciator,p2.name  || ' ' || p2.surname as executor,strftime('%d',r.first_day),r.first_time,strftime('%d',r.second_day),r.second_time,r.rdate,s.status,r.comment
                        FROM profile p1,profile p2
                        JOIN request r ON p1.user_id = r.iniciator_id
                        JOIN request ON p2.user_id = r.executor_id
                        JOIN status s ON r.status = s.id
                        WHERE r.status in (0,1) and r.executor_id = ?
                        ORDER BY r.rdate""",
                        (user_id,)
                       ).fetchall()

#Получить список старых запросов(для клиента)
async def get_old_requests_client(user_id)->list:
    return cur.execute("""
                        SELECT DISTINCT r.id,p1.name || ' ' || p1.surname AS iniciator,p2.name  || ' ' || p2.surname as executor,r.executor_id,strftime('%d',r.first_day),r.first_time,strftime('%d',r.second_day),r.second_time,r.rdate,s.status,r.comment
                        FROM profile p1,profile p2
                        JOIN request r ON p1.user_id = r.iniciator_id
                        JOIN request ON p2.user_id = r.executor_id
                        JOIN status s ON r.status = s.id
                        WHERE julianday(date('now','3 hours')) - julianday(r.rdate) <= 30 and r.status in (2,3) and (r.executor_id = ? or r.iniciator_id = ?)
                        ORDER BY r.rdate""",
                        (user_id,user_id,)
                       ).fetchall()

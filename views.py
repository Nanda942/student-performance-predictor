from django.shortcuts import render
from django.template import RequestContext
from django.contrib import messages
from django.http import HttpResponse
import os
import pickle
import pymysql
import os
from django.core.files.storage import FileSystemStorage
from datetime import datetime
import io
import base64
import numpy as np
import matplotlib.pyplot as plt
import smtplib
# ===== NEW IMPORTS FOR ML =====
import pandas as pd
from sklearn.linear_model import LogisticRegression


global uname

def ViewMarks(request):
    if request.method == 'GET':
       return render(request, 'ViewMarks.html', {}) 

def ViewMarksAction(request):
    if request.method == 'POST':
        global uname
        course = request.POST.get('t1', False)
        year = request.POST.get('t2', False)
        total = 0
        count = 0
        output='<table border=1 align=center width=100%><tr><th><font size="" color="black">Subject Name</th><th><font size="" color="black">Obtained Marks</th>'
        output+='</tr>'
        con = pymysql.connect(host='127.0.0.1',port = 3306,user = 'root', password = '', database = 'studentapp',charset='utf8')
        with con:
            cur = con.cursor()
            cur.execute("select subject_name,subject_marks from marks where student_name='"+uname+"' and course_year='"+year+"' and course_name='"+course+"'")
            rows = cur.fetchall()
            for row in rows:
                output+='<tr><td><font size="" color="black">'+row[0]+'</td><td><font size="" color="black">'+str(row[1])+'</td></tr>'
                total += row[1]
                count += 1
        output+='<tr><td>-</td><td>-</td></tr><tr><td><font size="" color="black">Total Marks</td><td><font size="" color="black">'+str(total)+'</td></tr>'
        output+='<tr><td><font size="" color="black">Average GPA</td><td><font size="" color="black">'+str(total/count)+'</td></tr>'
        output+= "</table></br></br></br></br>"        
        context= {'data':output}
        return render(request, 'StudentScreen.html', context)    


def ViewMessages(request):
    uname = request.session.get('uname')  # student username
    con = pymysql.connect(host='127.0.0.1', user='root', password='', database='studentapp')
    cur = con.cursor()

    cur.execute("SELECT sender_name, subject, message, message_date FROM messages WHERE receiver_name=%s", (uname,))
    rows = cur.fetchall()

    output = "<table border=1><tr><th>Sender</th><th>Subject</th><th>Message</th><th>Date</th></tr>"
    for r in rows:
        output += f"<tr><td>{r[0]}</td><td>{r[1]}</td><td>{r[2]}</td><td>{r[3]}</td></tr>"
    output += "</table>"

    return render(request, 'StudentScreen.html', {'data': output})

def DownloadMaterialAction(request):
    if request.method == 'GET':
        filename = request.GET.get('name', False)
        with open("PerformanceApp/static/files/"+filename, "rb") as file:
            content = file.read()
        file.close()
        response = HttpResponse(content,content_type='application/force-download')
        response['Content-Disposition'] = 'attachment; filename='+filename
        return response

def DownloadMaterials(request):
    if request.method == 'GET':
        global uname
        output='<table border=1 align=center width=100%><tr><th><font size="" color="black">Faculty Name</th><th><font size="" color="black">Material Name</th>'
        output+='<th><font size="" color="black">Description</th><th><font size="" color="black">Filename</th>'
        output+='<th><font size="" color="black">Upload Date</th><th><font size="" color="black">Click Here to Download</th>'
        output+='</tr>'
        con = pymysql.connect(host='127.0.0.1',port = 3306,user = 'root', password = '', database = 'studentapp',charset='utf8')
        with con:
            cur = con.cursor()
            cur.execute("select * from uploadmaterial")
            rows = cur.fetchall()
            for row in rows:
                output+='<tr><td><font size="" color="black">'+row[0]+'</td><td><font size="" color="black">'+str(row[1])+'</td>'
                output+='<td><font size="" color="black">'+row[2]+'</td><td><font size="" color="black">'+str(row[3])+'</td>'
                output+='<td><font size="" color="black">'+row[4]+'</td>'
                output+='<td><a href=\'DownloadMaterialAction?name='+str(row[3])+'\'><font size=3 color=black>Download</font></a></td></tr>' 
        output+= "</table></br></br></br></br>"        
        context= {'data':output}
        return render(request, 'StudentScreen.html', context) 





def ViewAssignments(request):
    if request.method == 'GET':
        global uname
        output='<table border=1 align=center width=100%><tr><th><font size="" color="black">Faculty Name</th><th><font size="" color="black">Course Name</th>'
        output+='<th><font size="" color="black">Subject Name</th><th><font size="" color="black">Course Year</th>'
        output+='<th><font size="" color="black">Assignment Task</th><th><font size="" color="black">Description</th>'
        output+='<th><font size="" color="black">Assignment Date</th>'
        output+='</tr>'
        con = pymysql.connect(host='127.0.0.1',port = 3306,user = 'root', password = '', database = 'studentapp',charset='utf8')
        with con:
            cur = con.cursor()
            cur.execute("select * from assignments")
            rows = cur.fetchall()
            for row in rows:
                output+='<tr><td><font size="" color="black">'+row[0]+'</td><td><font size="" color="black">'+str(row[1])+'</td>'
                output+='<td><font size="" color="black">'+row[2]+'</td><td><font size="" color="black">'+str(row[3])+'</td>'
                output+='<td><font size="" color="black">'+row[4]+'</td><td><font size="" color="black">'+str(row[5])+'</td>'
                output+='<td><font size="" color="black">'+row[6]+'</td></tr>' 
        output+= "</table></br></br></br></br>"        
        context= {'data':output}
        return render(request, 'StudentScreen.html', context) 


def ViewProgressReportAction(request):
    if request.method == 'POST':
        global uname
        sname = request.POST.get('sname', False)
        course = request.POST.get('t1', False)
        year = request.POST.get('t2', False)
        total = 0
        count = 0
        output='<table border=1 align=center width=100%><tr><th><font size="" color="black">Subject Name</th><th><font size="" color="black">Obtained Marks</th>'
        output+='</tr>'
        con = pymysql.connect(host='127.0.0.1',port = 3306,user = 'root', password = '', database = 'studentapp',charset='utf8')
        with con:
            cur = con.cursor()
            cur.execute("select subject_name,subject_marks from marks where student_name='"+sname+"' and course_year='"+year+"' and course_name='"+course+"'")
            rows = cur.fetchall()
            for row in rows:
                output+='<tr><td><font size="" color="black">'+row[0]+'</td><td><font size="" color="black">'+str(row[1])+'</td></tr>'
                total += row[1]
                count += 1
        output+='<tr><td>-</td><td>-</td></tr><tr><td><font size="" color="black">Total Marks</td><td><font size="" color="black">'+str(total)+'</td></tr>'
        output+='<tr><td><font size="" color="black">Average GPA</td><td><font size="" color="black">'+str(total/count)+'</td></tr>'
        output+= "</table></br></br></br></br>"        
        context= {'data':output}
        return render(request, 'FacultyScreen.html', context)    

def ViewProgressReport(request):
    if request.method == 'GET':
        output = '<tr><td><font size="3" color="black"><b>Choose&nbsp;Student&nbsp;Names</b></td>'
        output += '<td><select name="sname">'
        con = pymysql.connect(host='127.0.0.1',port = 3306,user = 'root', password = '', database = 'studentapp',charset='utf8')
        with con:
            cur = con.cursor()
            cur.execute("select username from student")
            rows = cur.fetchall()
            for row in rows:
                output += '<option value="'+row[0]+'">'+row[0]+'</option>'
        output += "</select></td></tr>"
        context= {'data1': output}
        return render(request, 'ViewProgressReport.html', context)

def sendMail(subject, msg, email):
    print("sending reminder to mail")
    em = []
    em.append(email)
    with smtplib.SMTP_SSL('smtp.gmail.com', 465) as connection:
        email_address = 'kaleem202120@gmail.com'
        email_password = 'xyljzncebdxcubjq'
        connection.login(email_address, email_password)
        connection.sendmail(from_addr="kaleem202120@gmail.com", to_addrs=em, msg="Subject : "+subject+"\n"+msg) 
# ================= NEW: PERFORMANCE HELPERS =================

def getAverageMarks(sname):
    con = pymysql.connect(host='127.0.0.1', user='root', password='', database='studentapp')
    with con:
        cur = con.cursor()
        cur.execute("SELECT AVG(subject_marks) FROM marks WHERE student_name=%s", (sname,))
        row = cur.fetchone()
        return row[0] or 0

def getAttendancePercent(sname):
    con = pymysql.connect(host='127.0.0.1', user='root', password='', database='studentapp')
    with con:
        cur = con.cursor()
        cur.execute("SELECT total_classes, attended_classes FROM attendance_summary WHERE student_name=%s", (sname,))
        row = cur.fetchone()
        if row and row[0] > 0:
            return (row[1] / row[0]) * 100
    return 0

def getAssignmentScore(sname):
    con = pymysql.connect(host='127.0.0.1', user='root', password='', database='studentapp')
    with con:
        cur = con.cursor()
        cur.execute("SELECT COUNT(*) FROM assignment_submission WHERE student_name=%s AND submitted=1", (sname,))
        return cur.fetchone()[0]
       

def getEmail(sname):
    email = ""
    con = pymysql.connect(host='127.0.0.1',port = 3306,user = 'root', password = '', database = 'studentapp',charset='utf8')
    with con:
        cur = con.cursor()
        cur.execute("select email from student where username='"+sname+"'")
        rows = cur.fetchall()
        for row in rows:
            email = row[0]
            break
    return email    

def StudentMessagingAction(request):
    uname = request.session.get('uname')  # student username
    faculty = request.POST['sname']       # teacher username
    subject = request.POST['t1']
    message = request.POST['t2']
    today = datetime.now().strftime("%Y-%m-%d")

    con = pymysql.connect(host='127.0.0.1', user='root', password='', database='studentapp')
    with con:
        cur = con.cursor()
        cur.execute("""
            INSERT INTO messages(sender_name, receiver_name, subject, message, message_date)
            VALUES(%s,%s,%s,%s,%s)
        """, (uname, faculty, subject, message, today))
        con.commit()

    return render(request,'StudentScreen.html',{'data':'Message sent'})
    
def Messaging(request):
    if request.method == 'GET':
        output = '<tr><td><font size="3" color="black"><b>Choose&nbsp;Student&nbsp;Name</b></td>'
        output += '<td><select name="sname">'
        con = pymysql.connect(host='127.0.0.1',port = 3306,user = 'root', password = '', database = 'studentapp',charset='utf8')
        with con:
            cur = con.cursor()
            cur.execute("select username from student")
            rows = cur.fetchall()
            for row in rows:
                output += '<option value="'+row[0]+'">'+row[0]+'</option>'
        output += "</select></td></tr>"
        context= {'data1': output}
        return render(request, 'Messaging.html', context)

def ViewMarksAction(request):
    uname = request.session.get('uname')
    if not uname:
        return render(request, 'StudentLogin.html')

    con = pymysql.connect(host='127.0.0.1', user='root', password='', database='studentapp')
    cur = con.cursor()
    cur.execute("SELECT subject_name, subject_marks FROM marks WHERE student_name=%s", (uname,))
    rows = cur.fetchall()

    output = "<table border=1><tr><th>Subject</th><th>Marks</th></tr>"
    for r in rows:
        output += f"<tr><td>{r[0]}</td><td>{r[1]}</td></tr>"
    output += "</table>"

    return render(request, 'StudentScreen.html', {'data': output})


def AddMarks(request):
    if request.method == 'GET':
        output = '<tr><td><font size="3" color="black"><b>Choose&nbsp;Student&nbsp;Names</b></td>'
        output += '<td><select name="sname">'
        con = pymysql.connect(host='127.0.0.1',port = 3306,user = 'root', password = '', database = 'studentapp',charset='utf8')
        with con:
            cur = con.cursor()
            cur.execute("select username from student")
            rows = cur.fetchall()
            for row in rows:
                output += '<option value="'+row[0]+'">'+row[0]+'</option>'
        output += "</select></td></tr>"
        context= {'data1': output}
        return render(request, 'AddMarks.html', context)

def UploadMaterialAction(request):
    if request.method == 'POST':
        uname = request.session.get('uname')   # ✅ get logged-in faculty

        material = request.POST.get('t1')
        desc = request.POST.get('t2')
        filename = request.FILES['t3'].name
        myfile = request.FILES['t3'].read()

        now = datetime.now()
        current_date = now.strftime("%Y-%m-%d")

        con = pymysql.connect(host='127.0.0.1', user='root', password='', database='studentapp')
        with con:
            cur = con.cursor()
            cur.execute("""
                INSERT INTO uploadmaterial
                VALUES(%s,%s,%s,%s,%s)
            """, (uname, material, desc, filename, current_date))
            con.commit()

        # save file
        path = "PerformanceApp/static/files/" + filename
        with open(path, "wb") as f:
            f.write(myfile)

        return render(request, 'UploadMaterial.html', {'data': 'Material uploaded successfully'})

def UploadMaterial(request):
    if request.method == 'GET':
       return render(request, 'UploadMaterial.html', {}) 

def CreateAssignmentsAction(request):
    if request.method == 'POST':
        uname = request.session.get('uname')  # ✅ get logged-in user

        course = request.POST.get('t1')
        subject = request.POST.get('t2')
        year = request.POST.get('t3')
        assignment = request.POST.get('t4')
        desc = request.POST.get('t5')
        dd = request.POST.get('t6')

        con = pymysql.connect(host='127.0.0.1', user='root', password='', database='studentapp')
        with con:
            cur = con.cursor()
            cur.execute("""
                INSERT INTO assignments
                VALUES(%s,%s,%s,%s,%s,%s,%s)
            """, (uname, course, subject, year, assignment, desc, dd))
            con.commit()

        return render(request, 'CreateAssignments.html', {'data': 'Assignment created successfully'})

def CreateAssignments(request):
    if request.method == 'GET':
       return render(request, 'CreateAssignments.html', {}) 

def AddAttendanceAction(request):
    if request.method == 'POST':
        global uname

        # ✅ CHANGED HERE
        present_students = request.POST.getlist('present')

        now = datetime.now()
        current_date = now.strftime("%Y-%m-%d")

        db_connection = pymysql.connect(
            host='127.0.0.1',
            port=3306,
            user='root',
            password='',
            database='studentapp',
            charset='utf8'
        )

        db_cursor = db_connection.cursor()

        # ✅ GET ALL STUDENTS ONCE
        db_cursor.execute("SELECT username FROM student")
        all_students = [row[0] for row in db_cursor.fetchall()]

        # ✅ SINGLE LOOP (handles both present + absent)
        for student in all_students:

            db_cursor.execute(
                "SELECT total_classes, attended_classes FROM attendance_summary WHERE student_name=%s",
                (student,)
            )
            row = db_cursor.fetchone()

            if student in present_students:
                # ✅ PRESENT
                db_cursor.execute(
                    "INSERT INTO student_attendance VALUES(%s,%s,%s)",
                    (student, uname, current_date)
                )

                if row:
                    db_cursor.execute("""
                        UPDATE attendance_summary
                        SET total_classes=%s, attended_classes=%s
                        WHERE student_name=%s
                    """, (row[0]+1, row[1]+1, student))
                else:
                    db_cursor.execute("""
                        INSERT INTO attendance_summary VALUES(%s, %s, %s)
                    """, (student, 1, 1))

            else:
                # ❌ ABSENT
                if row:
                    db_cursor.execute("""
                        UPDATE attendance_summary
                        SET total_classes=%s
                        WHERE student_name=%s
                    """, (row[0]+1, student))
                else:
                    db_cursor.execute("""
                        INSERT INTO attendance_summary VALUES(%s, %s, %s)
                    """, (student, 1, 0))

        db_connection.commit()

        output = "Attendance marked & summary updated successfully"
        return render(request, 'FacultyScreen.html', {'data': output})
            

def AddAttendance(request):
    if request.method == 'GET':
        output = '''
        <style>
            .student {
                padding: 6px;
                border-radius: 6px;
                margin-bottom: 4px;
                display: inline-block;
                width: 200px;
            }
            .present {
                background-color: #d4edda;
                color: green;
            }
            .absent {
                background-color: #f8d7da;
                color: red;
            }
            .progress-container {
                width: 100%;
                background: #ddd;
                border-radius: 10px;
                margin-top: 10px;
            }
            .progress-bar {
                height: 20px;
                background: green;
                width: 0%;
                border-radius: 10px;
                text-align: center;
                color: white;
            }
        </style>

        <tr>
            <td><b>Mark Attendance</b></td>
            <td>
        '''

        con = pymysql.connect(host='127.0.0.1', user='root', password='', database='studentapp')
        with con:
            cur = con.cursor()
            cur.execute("select username from student")
            rows = cur.fetchall()

            for row in rows:
                output += f'''
                <div class="student absent" id="box_{row[0]}">
                    <input type="checkbox" name="present" value="{row[0]}" 
                    onclick="updateUI('{row[0]}')"> {row[0]}
                </div>
                '''

        output += '''
            <br><br>

            <b>Present: <span id="presentCount">0</span></b><br>
            <b>Absent: <span id="absentCount">0</span></b>

            <div class="progress-container">
                <div id="progressBar" class="progress-bar">0%</div>
            </div>

            </td>
        </tr>

        <script>
        function updateUI(name) {
            let checkbox = document.querySelector(`input[value="${name}"]`);
            let box = document.getElementById("box_" + name);

            if (checkbox.checked) {
                box.classList.remove("absent");
                box.classList.add("present");
            } else {
                box.classList.remove("present");
                box.classList.add("absent");
            }

            updateCount();
        }

        function updateCount() {
            let checkboxes = document.getElementsByName("present");
            let total = checkboxes.length;
            let present = 0;

            for (let i = 0; i < total; i++) {
                if (checkboxes[i].checked) {
                    present++;
                }
            }

            let absent = total - present;

            document.getElementById("presentCount").innerText = present;
            document.getElementById("absentCount").innerText = absent;

            let percent = total === 0 ? 0 : (present / total) * 100;
            let bar = document.getElementById("progressBar");
            bar.style.width = percent + "%";
            bar.innerText = Math.round(percent) + "%";
        }

        window.onload = updateCount;
        </script>
        '''

        return render(request, 'AddAttendance.html', {'data1': output})

def SchoolPerformance(request):
    if request.method == 'GET':
        output = ''
        output+='<table border=1 align=center width=100%><tr><th><font size="" color="black">Teacher Name</th><th><font size="" color="black">Average Students Performance Grade</th>'
        output+='</tr>'
        scores = []
        labels = []
        con = pymysql.connect(host='127.0.0.1',port = 3306,user = 'root', password = '', database = 'studentapp',charset='utf8')
        with con:
            cur = con.cursor()
            cur.execute("select faculty_name, avg(subject_marks) from marks group by faculty_name")
            rows = cur.fetchall()
            for row in rows:
                scores.append(row[1])
                labels.append(row[0])
                output+='<tr><td><font size="" color="black">'+row[0]+'</td><td><font size="" color="black">'+str(row[1])+'</td></tr>'
        output+= "</table></br>"        
        scores = np.asarray(scores)
        labels = np.asarray(labels)
        plt.pie(scores, labels=labels, autopct='%1.1f%%')
        buf = io.BytesIO()
        plt.savefig(buf, format='png', bbox_inches='tight')
        plt.title("Teacher's Effectiveness Based on Student Performance Grades")
        plt.close()
        img_b64 = base64.b64encode(buf.getvalue()).decode()    
        context= {'data':output, 'img': img_b64}
        return render(request, 'AdminScreen.html', context)         



def AdminLogin(request):
    if request.method == 'GET':
       return render(request, 'AdminLogin.html', {})    

def StudentLogin(request):
    if request.method == 'GET':
       return render(request, 'StudentLogin.html', {})

def AddFaculty(request):
    if request.method == 'GET':
       return render(request, 'AddFaculty.html', {})

def AddStudent(request):
    if request.method == 'GET':
       return render(request, 'AddStudent.html', {})    
def AddStudentAction(request):
    if request.method == 'POST':
        student = request.POST.get('t1')
        gender = request.POST.get('t2')
        contact = request.POST.get('t3')
        email = request.POST.get('t4')
        course = request.POST.get('t5')
        year = request.POST.get('t6')
        username = request.POST.get('t7')
        password = request.POST.get('t8')

        status = "none"

        con = pymysql.connect(host='127.0.0.1', user='root', password='', database='studentapp')
        with con:
            cur = con.cursor()
            cur.execute("SELECT username FROM student")
            rows = cur.fetchall()
            for row in rows:
                if row[0] == username:
                    status = "Username already exists"
                    break

        if status == "none":
            db_connection = pymysql.connect(host='127.0.0.1', user='root', password='', database='studentapp')
            db_cursor = db_connection.cursor()
            db_cursor.execute("""
                INSERT INTO student(student_name, gender, contact_no, email, course, course_year, username, password)
                VALUES (%s,%s,%s,%s,%s,%s,%s,%s)
            """, (student, gender, contact, email, course, year, username, password))
            db_connection.commit()

            if db_cursor.rowcount == 1:
                status = "Student details added"

        return render(request, 'AddStudent.html', {'data': status})


def index(request):
    if request.method == 'GET':
       return render(request, 'index.html', {})

def FacultyLogin(request):
    if request.method == 'GET':
       return render(request, 'FacultyLogin.html', {})

def AdminLoginAction(request):
    if request.method == 'POST':
        global uname
        username = request.POST.get('t1', False)
        password = request.POST.get('t2', False)
        if username == 'admin' and password == 'admin':
            context= {'data':'welcome '+username}
            return render(request, 'AdminScreen.html', context)
        else:
            context= {'data':'login failed'}
            return render(request, 'AdminLogin.html', context)

def FacultyLoginAction(request):
    if request.method == 'POST':
        global uname
        username = request.POST.get('t1', False)
        password = request.POST.get('t2', False)
        index = 0
        con = pymysql.connect(host='127.0.0.1',port = 3306,user = 'root', password = '', database = 'studentapp',charset='utf8')
        with con:    
            cur = con.cursor()
            cur.execute("select username, password FROM faculty")
            rows = cur.fetchall()
            for row in rows:
                if row[0] == username and password == row[1]:
                    request.session['uname'] = username

                    index = 1
                    break		
        if index == 1:
            context= {'data':'welcome '+username}
            return render(request, 'FacultyScreen.html', context)
        else:
            context= {'data':'login failed'}
            return render(request, 'FacultyLogin.html', context)        
    
def StudentLoginAction(request):
    if request.method == 'POST':
        username = request.POST.get('t1')
        password = request.POST.get('t2')

        con = pymysql.connect(host='127.0.0.1', user='root', password='', database='studentapp')
        with con:
            cur = con.cursor()
            cur.execute("SELECT username, password FROM student")
            rows = cur.fetchall()

            for row in rows:
                if row[0] == username and row[1] == password:
                    request.session['uname'] = username   # ✅ STORE IN SESSION
                    return render(request, 'StudentScreen.html', {'data': 'welcome ' + username})

        return render(request, 'StudentLogin.html', {'data': 'login failed'})

def ViewFaculty(request):
    if request.method == 'GET':
        output = ''
        output+='<table border=1 align=center width=100%><tr>'
        output+='<th>Faculty Name</th><th>Gender</th>'
        output+='<th>Contact No</th><th>Email ID</th>'
        output+='<th>Qualification</th><th>Experience</th>'
        output+='<th>Teaching Subjects</th>'
        output+='<th>Username</th><th>Password</th><th>Action</th></tr>'

        con = pymysql.connect(host='127.0.0.1',port=3306,user='root',password='',database='studentapp',charset='utf8')
        with con:
            cur = con.cursor()
            cur.execute("select * from faculty")
            rows = cur.fetchall()

            for row in rows:
                output += '<tr>'
                output += '<td>'+row[0]+'</td>'
                output += '<td>'+str(row[1])+'</td>'
                output += '<td>'+row[2]+'</td>'
                output += '<td>'+row[3]+'</td>'
                output += '<td>'+row[4]+'</td>'
                output += '<td>'+row[5]+'</td>'
                output += '<td>'+row[6]+'</td>'
                output += '<td>'+row[7]+'</td>'
                output += '<td>'+row[8]+'</td>'

                # 🔥 DELETE BUTTON
                output += "<td><a href='DeleteFaculty?fname="+row[7]+"' style='color:red;'>Delete</a></td>"

                output += '</tr>'

        output+= "</table></br></br></br></br>"        
        context= {'data':output}
        return render(request, 'AdminScreen.html', context)

def AddFacultyAction(request):
    if request.method == 'POST':
        faculty = request.POST.get('t1', False)
        gender = request.POST.get('t2', False)
        contact = request.POST.get('t3', False)
        email = request.POST.get('t4', False)
        qualification = request.POST.get('t5', False)
        experience = request.POST.get('t6', False)
        teaching = request.POST.get('t7', False)
        username = request.POST.get('t8', False)
        password = request.POST.get('t9', False)
        status = "none"
        con = pymysql.connect(host='127.0.0.1',port = 3306,user = 'root', password = '', database = 'studentapp',charset='utf8')
        with con:    
            cur = con.cursor()
            cur.execute("select username FROM faculty")
            rows = cur.fetchall()
            for row in rows:
                if row[0] == username:
                    status = "Username already exists"
                    break
        if status == "none":
            db_connection = pymysql.connect(host='127.0.0.1',port = 3306,user = 'root', password = '', database = 'studentapp',charset='utf8')
            db_cursor = db_connection.cursor()
            student_sql_query = "INSERT INTO faculty(faculty_name,gender,contact_no,email,qualification,experience,teaching_subjects,username,password) VALUES('"+faculty+"','"+gender+"','"+contact+"','"+email+"','"+qualification+"','"+experience+"','"+teaching+"','"+username+"','"+password+"')"
            db_cursor.execute(student_sql_query)
            db_connection.commit()
            print(db_cursor.rowcount, "Record Inserted")
            if db_cursor.rowcount == 1:
                status = "Faculty details added"
        context= {'data': status}
        return render(request, 'AddFaculty.html', context)

def DeleteFaculty(request):
    fname = request.GET.get('fname')

    con = pymysql.connect(host='127.0.0.1', user='root', password='', database='studentapp')
    with con:
        cur = con.cursor()

        # 🔥 DELETE RELATED DATA
        cur.execute("DELETE FROM marks WHERE faculty_name=%s", (fname,))
        cur.execute("DELETE FROM assignments WHERE faculty_name=%s", (fname,))
        cur.execute("DELETE FROM messages WHERE sender_name=%s OR receiver_name=%s", (fname, fname))
        cur.execute("DELETE FROM uploadmaterial WHERE faculty_name=%s", (fname,))

        # 🔥 DELETE FACULTY
        cur.execute("DELETE FROM faculty WHERE username=%s", (fname,))

        con.commit()

    return render(request, 'AdminScreen.html', {'data': 'Faculty and all related data deleted'})

def ViewStudent(request):
    if request.method == 'GET':
        output = ''
        output+='<table border=1 align=center width=100%><tr>'
        output+='<th>Student Name</th><th>Gender</th>'
        output+='<th>Contact No</th><th>Email ID</th>'
        output+='<th>Course Name</th><th>Year</th>'
        output+='<th><font size="" color="black">Username</th><th><font size="" color="black">Password</th><th><font size="" color="black">Action</th></tr>'

        con = pymysql.connect(host='127.0.0.1',port=3306,user='root',password='',database='studentapp',charset='utf8')
        with con:
            cur = con.cursor()
            cur.execute("select * from student")
            rows = cur.fetchall()

            for row in rows:
                output += '<tr>'
                output += '<td>'+row[0]+'</td>'
                output += '<td>'+str(row[1])+'</td>'
                output += '<td>'+row[2]+'</td>'
                output += '<td>'+row[3]+'</td>'
                output += '<td>'+row[4]+'</td>'
                output += '<td>'+row[5]+'</td>'
                output += '<td>'+row[6]+'</td>'
                output += '<td>'+row[7]+'</td>'

                # 🔥 DELETE BUTTON ADDED HERE
                output += "<td><a href='DeleteStudent?sname="+row[6]+"' style='color:red;'>Delete</a></td>"

                output += '</tr>'

        output+= "</table></br></br></br></br>"        
        context= {'data':output}
        return render(request, 'AdminScreen.html', context) 

def AddAttendanceAction(request):
    if request.method == 'POST':
        uname = request.session.get('uname')

        # ✅ NEW (matches checkbox UI)
        present_students = request.POST.getlist('present')

        now = datetime.now()
        current_date = now.strftime("%Y-%m-%d")

        db_connection = pymysql.connect(
            host='127.0.0.1',
            user='root',
            password='',
            database='studentapp',
            charset='utf8'
        )
        db_cursor = db_connection.cursor()

        # ✅ GET ALL STUDENTS
        db_cursor.execute("SELECT username FROM student")
        all_students = [row[0] for row in db_cursor.fetchall()]

        for student in all_students:

            # check if summary exists
            db_cursor.execute(
                "SELECT total_classes, attended_classes FROM attendance_summary WHERE student_name=%s",
                (student,)
            )
            row = db_cursor.fetchone()

            if student in present_students:
                # ✅ PRESENT
                db_cursor.execute(
                    "INSERT INTO student_attendance VALUES(%s,%s,%s)",
                    (student, uname, current_date)
                )

                if row:
                    db_cursor.execute("""
                        UPDATE attendance_summary
                        SET total_classes=%s, attended_classes=%s
                        WHERE student_name=%s
                    """, (row[0]+1, row[1]+1, student))
                else:
                    db_cursor.execute("""
                        INSERT INTO attendance_summary VALUES(%s, %s, %s)
                    """, (student, 1, 1))

            else:
                # ❌ ABSENT
                if row:
                    db_cursor.execute("""
                        UPDATE attendance_summary
                        SET total_classes=%s
                        WHERE student_name=%s
                    """, (row[0]+1, student))
                else:
                    db_cursor.execute("""
                        INSERT INTO attendance_summary VALUES(%s, %s, %s)
                    """, (student, 1, 0))

        db_connection.commit()

        return render(request, 'FacultyScreen.html',
                      {'data': "Attendance marked successfully"})

def DeleteStudent(request):
    sname = request.GET.get('sname')

    con = pymysql.connect(host='127.0.0.1', user='root', password='', database='studentapp')
    with con:
        cur = con.cursor()

        # 🔥 DELETE RELATED DATA FIRST
        cur.execute("DELETE FROM marks WHERE student_name=%s", (sname,))
        cur.execute("DELETE FROM attendance_summary WHERE student_name=%s", (sname,))
        cur.execute("DELETE FROM student_attendance WHERE student_name=%s", (sname,))
        cur.execute("DELETE FROM messages WHERE sender_name=%s OR receiver_name=%s", (sname, sname))
        cur.execute("DELETE FROM assignment_submission WHERE student_name=%s", (sname,))

        # 🔥 DELETE STUDENT
        cur.execute("DELETE FROM student WHERE username=%s", (sname,))

        con.commit()

    return render(request, 'AdminScreen.html', {'data': 'Student and all related data deleted'})
# ================= NEW: ML RISK PREDICTION =================

def predictStudentRisk(sname):
    marks = getAverageMarks(sname)
    attendance = getAttendancePercent(sname)
    assignments = getAssignmentScore(sname)

    # Sample training data
    data = {
        'marks': [85, 70, 40, 30, 90, 55, 20],
        'attendance': [90, 75, 60, 40, 95, 65, 30],
        'assignments': [5, 4, 2, 1, 5, 3, 0],
        'risk': ['Low', 'Low', 'Medium', 'High', 'Low', 'Medium', 'High']
    }

    df = pd.DataFrame(data)
    X = df[['marks', 'attendance', 'assignments']]
    y = df['risk']

    model = LogisticRegression()
    model.fit(X, y)

    prediction = model.predict([[marks, attendance, assignments]])[0]
    return prediction, marks, attendance, assignments

# ================= NEW: STUDENT RISK PREDICTION =================

def ViewStudentRisk(request):
    if request.method == 'GET':
        return render(request, 'ViewStudentRisk.html', {})

def ViewStudentRiskAction(request):
    if request.method == 'POST':
        sname = request.POST.get('sname')

        # If ML function not ready, use safe fallback
        try:
            risk, marks, attendance, assignments = predictStudentRisk(sname)
        except:
            marks = 0
            attendance = 0
            assignments = 0
            risk = "Unknown"

        # ===== CONDONATION LOGIC ADDED =====
        condonation_msg = ""

        con = pymysql.connect(host='127.0.0.1', user='root', password='', database='studentapp')
        with con:
            cur = con.cursor()
            cur.execute("SELECT total_classes, attended_classes FROM attendance_summary WHERE student_name=%s", (sname,))
            row = cur.fetchone()

            if row:
                total_classes = row[0]
                attended_classes = row[1]

                if total_classes > 0:
                    attendance_percent = (attended_classes / total_classes) * 100
                else:
                    attendance_percent = 0
                if attendance_percent < 75:
                    x = int((3 * total_classes) - (4 * attended_classes))
                    if x < 0:
                        x = 0
                    condonation_msg = f"You need to attend {x} more classes continuously to avoid condonation fee."
                else:
                    condonation_msg = "No condonation required."
            else:
                condonation_msg = "No attendance data available."

        # Auto alert if high risk
        if risk == "High":
            try:
                email = getEmail(sname)
                sendMail(
                    "High Risk Alert",
                    f"{sname} is at HIGH RISK.\nMarks: {marks}\nAttendance: {attendance:.2f}%",
                    email
                )
            except:
                print("Email failed")

        output = f"""
        <h3>Prediction Result</h3>
        Average Marks: {marks} <br>
        Attendance: {attendance:.2f}% <br>
        Assignments Submitted: {assignments} <br>
        <b>Risk Level: {risk}</b><br><br>

        <font color='red'><b>{condonation_msg}</b></font>
        """

        return render(request, 'FacultyScreen.html', {'data': output})

def StudentMessaging(request):
    if request.method == 'GET':
        uname = request.session.get('uname')

        output = '<tr><td><b>Choose Teacher Name</b></td>'
        output += '<td><select name="sname">'

        con = pymysql.connect(host='127.0.0.1', user='root', password='', database='studentapp')
        with con:
            cur = con.cursor()
            cur.execute("SELECT username FROM faculty")
            rows = cur.fetchall()
            for row in rows:
                output += f'<option value="{row[0]}">{row[0]}</option>'

        output += "</select></td></tr>"

        return render(request, 'StudentMessaging.html', {'data1': output})
    
def MessagingAction(request):
    if request.method == 'POST':
        uname = request.session.get('uname')

        if not uname:
            return render(request, 'FacultyLogin.html', {'data': 'Session expired. Please login again.'})

        student = request.POST.get('sname')
        subject = request.POST.get('t1')
        message = request.POST.get('t2')

        now = datetime.now().strftime("%Y-%m-%d")

        con = pymysql.connect(host='127.0.0.1', user='root', password='', database='studentapp')
        with con:
            cur = con.cursor()
            cur.execute("""
                INSERT INTO messages
                VALUES(%s,%s,%s,%s,%s)
            """, (uname, student, subject, message, now))
            con.commit()

        return render(request, 'FacultyScreen.html', {'data': 'Message sent successfully'})
    
def AddMarksAction(request):
    uname = request.session.get('uname')
    if not uname:
        return render(request, 'FacultyLogin.html')

    sname = request.POST.get('sname')
    course = request.POST.get('t1')
    subject = request.POST.get('t2')
    year = request.POST.get('t3')
    marks = request.POST.get('t4')
    feedback = request.POST.get('t5')
    now = datetime.now().strftime("%Y-%m-%d")

    con = pymysql.connect(host='127.0.0.1', user='root', password='', database='studentapp')
    with con:
        cur = con.cursor()
        cur.execute(
            "INSERT INTO marks VALUES(%s,%s,%s,%s,%s,%s,%s,%s)",
            (sname, uname, course, year, subject, marks, feedback, now)
        )
        con.commit()

    return render(request, 'FacultyScreen.html', {'data': 'Marks added successfully'})

def ViewStudentMessages(request):
    uname = request.session.get('uname')   # teacher username

    con = pymysql.connect(host='127.0.0.1', user='root', password='', database='studentapp')
    cur = con.cursor()

    cur.execute("""
        SELECT sender_name, subject, message, message_date
        FROM messages
        WHERE LOWER(receiver_name) = LOWER(%s)
    """, (uname,))

    rows = cur.fetchall()

    output = "<table border=1><tr><th>Sender Name</th><th>Subject</th><th>Message</th><th>Date</th></tr>"
    for r in rows:
        output += f"<tr><td>{r[0]}</td><td>{r[1]}</td><td>{r[2]}</td><td>{r[3]}</td></tr>"
    output += "</table>"

    return render(request,'FacultyScreen.html',{'data':output})

def ViewStudentMessages(request):
    uname = request.session.get('uname')  # teacher username

    con = pymysql.connect(host='127.0.0.1', user='root', password='', database='studentapp')
    cur = con.cursor()

    cur.execute("""
        SELECT sender_name, subject, message, message_date
        FROM messages
        WHERE receiver_name=%s
    """, (uname,))

    rows = cur.fetchall()

    output = "<table border=1><tr><th>Sender Name</th><th>Subject</th><th>Message</th><th>Date</th></tr>"
    for r in rows:
        output += f"<tr><td>{r[0]}</td><td>{r[1]}</td><td>{r[2]}</td><td>{r[3]}</td></tr>"
    output += "</table>"

    return render(request,'FacultyScreen.html',{'data':output})
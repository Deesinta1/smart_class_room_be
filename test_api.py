#!/usr/bin/env python
"""
Test script to demonstrate the Smart Classroom API
This script tests all the endpoints as specified in the documentation
"""

import requests
import json
import time

BASE_URL = "http://localhost:8000"

def test_register_teacher():
    """Test user registration as teacher"""
    url = f"{BASE_URL}/api/auth/register/"
    data = {
        "name": "Pak Andi",
        "email": "andi@gmail.com", 
        "password": "password123",
        "role": "teacher"
    }
    
    response = requests.post(url, json=data)
    print(f"Register Teacher: {response.status_code}")
    print(f"Response: {response.json()}")
    return response.json() if response.status_code == 201 else None

def test_register_student():
    """Test user registration as student"""
    url = f"{BASE_URL}/api/auth/register/"
    data = {
        "name": "Budi",
        "email": "budi@gmail.com",
        "password": "password123", 
        "role": "student"
    }
    
    response = requests.post(url, json=data)
    print(f"Register Student: {response.status_code}")
    print(f"Response: {response.json()}")
    return response.json() if response.status_code == 201 else None

def test_login(email, password):
    """Test user login"""
    url = f"{BASE_URL}/api/auth/login/"
    data = {
        "email": email,
        "password": password
    }
    
    response = requests.post(url, json=data)
    print(f"Login {email}: {response.status_code}")
    print(f"Response: {response.json()}")
    return response.json() if response.status_code == 200 else None

def test_create_class(access_token):
    """Test class creation by teacher"""
    url = f"{BASE_URL}/api/classes/"
    headers = {"Authorization": f"Bearer {access_token}"}
    data = {
        "name": "Pemrograman Dasar",
        "description": "Belajar dasar pemrograman"
    }
    
    response = requests.post(url, json=data, headers=headers)
    print(f"Create Class: {response.status_code}")
    print(f"Response: {response.json()}")
    return response.json() if response.status_code == 201 else None

def test_list_classes(access_token):
    """Test listing classes"""
    url = f"{BASE_URL}/api/classes/"
    headers = {"Authorization": f"Bearer {access_token}"}
    
    response = requests.get(url, headers=headers)
    print(f"List Classes: {response.status_code}")
    print(f"Response: {response.json()}")
    return response.json() if response.status_code == 200 else []

def test_join_class(access_token, class_code):
    """Test joining a class"""
    url = f"{BASE_URL}/api/classes/join/"
    headers = {"Authorization": f"Bearer {access_token}"}
    data = {"code": class_code}
    
    response = requests.post(url, json=data, headers=headers)
    print(f"Join Class: {response.status_code}")
    print(f"Response: {response.json()}")
    return response.json() if response.status_code == 200 else None

def test_create_material(access_token, class_id):
    """Test creating material"""
    url = f"{BASE_URL}/api/classes/{class_id}/materials/"
    headers = {"Authorization": f"Bearer {access_token}"}
    data = {
        "title": "Pengenalan Python",
        "content": "Python adalah bahasa pemrograman yang mudah dipelajari..."
    }
    
    response = requests.post(url, json=data, headers=headers)
    print(f"Create Material: {response.status_code}")
    print(f"Response: {response.json()}")
    return response.json() if response.status_code == 201 else None

def test_list_materials(access_token, class_id):
    """Test listing materials"""
    url = f"{BASE_URL}/api/classes/{class_id}/materials/"
    headers = {"Authorization": f"Bearer {access_token}"}
    
    response = requests.get(url, headers=headers)
    print(f"List Materials: {response.status_code}")
    print(f"Response: {response.json()}")
    return response.json() if response.status_code == 200 else []

def test_create_assignment(access_token, class_id):
    """Test creating assignment"""
    url = f"{BASE_URL}/api/classes/{class_id}/assignments/"
    headers = {"Authorization": f"Bearer {access_token}"}
    data = {
        "title": "Tugas 1",
        "description": "Buat program hello world",
        "deadline": "2025-01-10"
    }
    
    response = requests.post(url, json=data, headers=headers)
    print(f"Create Assignment: {response.status_code}")
    print(f"Response: {response.json()}")
    return response.json() if response.status_code == 201 else None

def test_submit_assignment(access_token, assignment_id):
    """Test submitting assignment"""
    url = f"{BASE_URL}/api/assignments/{assignment_id}/submit/"
    headers = {"Authorization": f"Bearer {access_token}"}
    data = {
        "answer": "print('Hello World')"
    }
    
    response = requests.post(url, json=data, headers=headers)
    print(f"Submit Assignment: {response.status_code}")
    print(f"Response: {response.json()}")
    return response.json() if response.status_code == 201 else None

def test_view_submissions(access_token, assignment_id):
    """Test viewing submissions"""
    url = f"{BASE_URL}/api/assignments/{assignment_id}/submissions/"
    headers = {"Authorization": f"Bearer {access_token}"}
    
    response = requests.get(url, headers=headers)
    print(f"View Submissions: {response.status_code}")
    print(f"Response: {response.json()}")
    return response.json() if response.status_code == 200 else []

def test_class_insight(access_token, class_id):
    """Test class insight"""
    url = f"{BASE_URL}/api/classes/{class_id}/insight/"
    headers = {"Authorization": f"Bearer {access_token}"}
    
    response = requests.get(url, headers=headers)
    print(f"Class Insight: {response.status_code}")
    print(f"Response: {response.json()}")
    return response.json() if response.status_code == 200 else {}

def main():
    print("=== Testing Smart Classroom API ===\n")
    
    # Wait a bit for server to be ready
    time.sleep(2)
    
    # 1. Register users
    print("1. Registering users...")
    teacher_data = test_register_teacher()
    student_data = test_register_student()
    print()
    
    # 2. Login users
    print("2. Logging in users...")
    teacher_login = test_login("andi@gmail.com", "password123")
    student_login = test_login("budi@gmail.com", "password123")
    print()
    
    if not teacher_login or not student_login:
        print("Login failed. Exiting...")
        return
    
    teacher_token = teacher_login['access']
    student_token = student_login['access']
    
    # 3. Create class (teacher)
    print("3. Creating class...")
    class_data = test_create_class(teacher_token)
    if not class_data:
        print("Class creation failed. Exiting...")
        return
    
    class_id = class_data['id']
    class_code = class_data['code']
    print()
    
    # 4. List classes
    print("4. Listing classes...")
    test_list_classes(teacher_token)
    test_list_classes(student_token)
    print()
    
    # 5. Join class (student)
    print("5. Student joining class...")
    join_result = test_join_class(student_token, class_code)
    print()
    
    # 6. Create material (teacher)
    print("6. Creating material...")
    material_data = test_create_material(teacher_token, class_id)
    print()
    
    # 7. List materials
    print("7. Listing materials...")
    test_list_materials(teacher_token, class_id)
    test_list_materials(student_token, class_id)
    print()
    
    # 8. Create assignment (teacher)
    print("8. Creating assignment...")
    assignment_data = test_create_assignment(teacher_token, class_id)
    if not assignment_data:
        print("Assignment creation failed. Exiting...")
        return
    
    assignment_id = assignment_data['id']
    print()
    
    # 9. Submit assignment (student)
    print("9. Student submitting assignment...")
    submission_data = test_submit_assignment(student_token, assignment_id)
    print()
    
    # 10. View submissions (teacher)
    print("10. Teacher viewing submissions...")
    test_view_submissions(teacher_token, assignment_id)
    print()
    
    # 11. Class insight (teacher)
    print("11. Class insight...")
    test_class_insight(teacher_token, class_id)
    print()
    
    print("=== API Testing Complete ===")

if __name__ == "__main__":
    main()
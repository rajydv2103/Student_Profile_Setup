from pathlib import Path

def create_student_profile(name, student_id, dept):
    if not name.strip() or not student_id.strip():
        raise ValueError('Name and Student ID cannot be empty.')
    profile_text = f'STUDENT PROFILE\nName: {name.strip()}\nID: {student_id.strip()}\nDept: {dept.strip()}\n'
    Path('profile.txt').write_text(profile_text, encoding='utf-8')
    print('[SUCCESS] Profile saved to profile.txt')

if __name__ == '__main__':
    try:
        create_student_profile("Raj Yadav", "26SSSE3020053", "AI & DS")
from flask import Blueprint,request,jsonify,session
from werkzeug.security import generate_password_hash,check_password_hash
from datetime import datetime,timedelta
import uuid
import re
from database import db
from models import Admin,PasswordResetToken

auth_bp=Blueprint('auth',__name__)

VALID_CATEGORIES=['Technology','Business','Design','Marketing','Data Science','Other']

def is_valid_email(email):
    return re.match(r'^[\w\.-]+@[\w\.-]+\.\w+$',email)

@auth_bp.route('/signup',methods=['POST'])
def signup():
    data=request.get_json()

    full_name=data.get('full_name','').strip()
    email=data.get('email','').strip().lower()
    password=data.get('password','')
    confirm_password=data.get('confirm_password','')

    if not all([full_name,email,password,confirm_password]):
        return jsonify({'error':'all fields are required'}),400
    
    if not is_valid_email(email):
        return jsonify({'error':'Invalid email format'}),400
    
    if len(password)<8:
        return jsonify({'error':'password must be at least 8 characters'}),400
    
    if password!=confirm_password:
        return jsonify({'error':'passwords do not match'}),400
    
    if Admin.query.filter_by(email=email).first():
        return jsonify({'error':'an account with this email already exists'}),409
    
    admin=Admin(
        full_name=full_name,
        email=email,
        password=generate_password_hash(password)
    )
    db.session.add(admin)
    db.session.commit()

    return jsonify({'message':'account created sucessfully please log in'}),201

@auth_bp.route('/login',methods=['POST'])
def login():
    data=request.get_json()
    email=data.get('email','').strip().lower()
    password=data.get('password','')
    remember_me=data.get('remember_me',False)

    if not email or not password:
        return jsonify({'error':'all fields are required'}),400
    
    admin=Admin.query.filter_by(email=email).first()

    if not admin or not check_password_hash(admin.password,password):
        return jsonify({'error':'Invalid email or password'}),401
    
    session['admin_id']=admin.id
    session.permanent=bool(remember_me)

    return jsonify({'message':'login sucessful','admin':'admin.to_dict()'}),200

@auth_bp.route('/forgot-password',methods=['POST'])
def forgot_password():
    data=request.get_json()
    email=data.get('email','').strip().lower()

    if not email:
        return jsonify({'error':'email is required'}),400
    
    admin=Admin.query.filter_by(email=email).first()
    if admin:
        token=str(uuid.uuid4())
        expires_at=datetime.now()+timedelta(hours=1)

        reset_token=PasswordResetToken(
            admin_id=admin.id,
            token=token,
            expires_at=expires_at

        )

        db.session.add(reset_token)
        db.session.commit()
        print(f'[RESET LINK]/api/auth/reset-password?token={token}')

    return jsonify({'message':'if this email is registered, a reset link has been sent'}),200
@auth_bp.route('/reset-password',methods=['POST'])
def reset_password():
    data=request.get_json()
    token=data.get('token','')
    new_password=data.get('new_password','')

    if not token or not new_password:
        return jsonify({'error':'token and new password are required'}),400
    
    if len(new_password)<8:
        return jsonify({'error':'password must be at least 8 characters'}),400
    
    reset_token=PasswordResetToken.query.filter_by(token=token,used=False).first()

    if not reset_token:
        return jsonify({'error':'Invalid or already used reset link'}),400
    
    if datetime.now()>reset_token.expires_at:
        return jsonify({'error':'reset link has expired please request a new one'}),400
    
    admin=Admin.query.get(reset_token.admin_id)
    admin.password=generate_password_hash(new_password)
    reset_token.used=True
    db.session.commit()
    return jsonify({'error':'password reset sucessfully please login'}),200

@auth_bp.route('/logout',methods=['POST'])
def logout():
    session.clear()
    return jsonify({'message':'logged out sucessfully'}),200

@auth_bp.route('/me',methods=['GET'])
def me():
    admin_id=session.get('admin_id')
    if not admin_id:
        return jsonify({'error':'Not authenticated'}),401
    
    admin=Admin.query.get(admin_id)
    if not admin:
        return jsonify({'error':'admin not found'}),404
    
    return jsonify({'admin':'admin.to_dict()'}),200

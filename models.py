from database import db
from datetime import datetime
class Admin(db.Model):
    _tablename_='admins'
    id=db.Column(db.Integer,primary_key=True)
    full_name=db.Column(db.String(100),nullable=False)
    email=db.Column(db.String(150),unique=True,nullable=False)
    password=db.Column(db.String(200),nullable=False)
    created_at=db.Column(db.DateTime,default=datetime.now)

    def to_dict(self):
        return{
            'id':self.id,
            'full_name':self.full_name,
            'email':self.email

        }
class Opportunity(db.Model):
    _tablename_='opportunities'
    id=db.Column(db.Integer,primary_key=True)
    admin_id=db.Column(db.Integer,nullable=False)
    name=db.Column(db.String(200),nullable=False)
    duration=db.Column(db.String(100),nullable=False)
    start_date=db.Column(db.String(50),nullable=False)
    description=db.Column(db.Text,nullable=False)
    skills=db.Column(db.String(500),nullable=False)
    category=db.Column(db.String(100),nullable=False)
    future_opportunities=db.Column(db.Text,nullable=False)
    max_applicants=db.Column(db.Integer,nullable=False)
    created_at=db.Column(db.DateTime,default=datetime.now)

    def to_dict(self):
        return{
            'id':self.id,
            'name':self.name,
            'duration':self.duration,
            'start_date':self.start_date,
            'description':self.description,
            'skills':self.skills,
            'category':self.category,
            'future_opportunities':self.future_opportunities,
            'max_applicants':self.max_applicants,
            'created_at':self.created_at.strftime('%Y-m-%d %H:%M:%S')
           
        }
class PasswordResetToken(db.Model):
        _table_name_='password_reset_tokes'
        id=db.Column(db.Integer,primary_key=True)
        admin_id=db.Column(db.Integer,nullable=False)
        token=db.Column(db.String(200),unique=True,nullable=False)
        expires_at=db.Column(db.DateTime,nullable=False)
        used=db.Column(db.Boolean,default=False)
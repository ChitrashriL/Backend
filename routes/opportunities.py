from flask import Blueprint,request,jsonify,session
from database import db
from models import Opportunity
opp_bp=Blueprint('opportunities',__name__)
VALID_CATEGORIES=['Technology','Bussiness','Design','Marketing','Data science','Other']
REQUIRED_FIELDS=['name','duration','start_date','description','skills','category','future_opportunities']

def get_logged_in_admin():
    return session.get('admin_id')

def build_opportunity_from_data(data,opportunity=None):
    for field in REQUIRED_FIELDS:
        if not data.get(field, '').strip():
            return None,f"'{field}' is required."
    if data['category'] not in VALID_CATEGORIES:
        return None, f"Invalid category choose from:{','.join(VALID_CATEGORIES)}"
    
    max_applicants=None
    if data.get('max_applicants'):
        try:
            max_applicants=int(data['max_applicants'])
        except ValueError:
            return None, 'max_applicants must be a number'
        
    if opportunity is None:
        opportunity=Opportunity()

    opportunity.name=data=['name'].strip()
    opportunity.duration=data['duration'].strip()
    opportunity.start_date=data['start_date'].strip()
    opportunity.description=data['description'].strip()
    opportunity.skills=data['skills'].strip()
    opportunity.category=data['category'].strip()
    opportunity.future_opportunities=data['future_opportunities'].strip()
    opportunity.max_applicants=max_applicants
    return opportunity,None

@opp_bp.route('/',methods=['GET'])
def get_opportunities():
    admin_id=get_logged_in_admin()
    if not admin_id:
        return jsonify({'error':'Not authenticated'}),401
    
    opportunities=Opportunity.query.filter_by(admin_id).order_by(Opportunity.created_at.desc()).all()
    return jsonify({'opportunities':[o.to_dict() for o in opportunities]}),200

@opp_bp.route('/',methods=['POST'])
def create_opportunity():
    admin_id=get_logged_in_admin()
    if not admin_id:
        return jsonify({'error':'Not authenticated'}),401
    
    data=request.get_json()
    opportunity,error=build_opportunity_from_data(data)
    if error:
        return jsonify({'error':error}),400
    
    opportunity.admin_id=admin_id
    db.session.add(opportunity)
    db.session.commit()
    return jsonify({'message':'opportunity created sucessfully','opportunity':opportunity.to_dict}),201

@opp_bp.route('/<int:opp_id>',methods=['GET'])
def get_opportunity(opp_id):
    admin_id=get_logged_in_admin()
    if not admin_id:
        return jsonify({'error':'Not authenticated'}),401
    
    opportunity= Opportunity.query.filter_by(id=opp_id,admin_id=admin_id).first()
    if not opportunity:
        return jsonify({'error':'opportunity not found'}),404
    return jsonify({'error':opportunity.to_dict()}),200

@opp_bp.route('/<int:opp_id>',methods=['PUT'])
def update_opportunity(opp_id):
    admin_id=get_logged_in_admin()
    if not admin_id:
        return jsonify({'error':'Not authenticated'}),401
    
    opportunity = opportunity.query.filter_by(id=opp_id,admin_id=admin_id).first()
    if not opportunity:
        return jsonify({'error':'opportunity not found or access denied'}),404
    data=request.get_json()
    opportunity,error=build_opportunity_from_data(data,opportunity)
    if error:
        return jsonify({'error':error}),400
    db.session.commit()
    return jsonify({'message':'opportunity updated sucessfully','opportunity':opportunity.to_dict}),200

@opp_bp.route('/<int:opp_id>',methods=['DELETE'])
def delete_opportunity(opp_id):
    admin_id=get_logged_in_admin()
    if not admin_id:
        return jsonify({'error':'Not authenicated'}),401
    opportunity= Opportunity.query.filter_by(id=opp_id,admin_id=admin_id).first()
    if not opportunity:
        return jsonify({'error':'opportunity not found or acess denied'}),404
    db.session.delete(opportunity)
    db.session.commit()
    return jsonify({'message':'opportunity deleted sucessfully'}),200
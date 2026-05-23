from odoo import http
from odoo.http import request


class ResourceController(http.Controller):
    @http.route('/api/resource/utilization', type='jsonrpc', auth='user')
    def get_utilization(self):
        employees = request.env['hr.employee'].sudo().search([])
        employee_data = []
        
        for emp in employees:
            emp._compute_workload() 
            
            task_recs = request.env['project.task'].sudo().search([
                ('user_ids', 'in', [emp.user_id.id] if emp.user_id else []),
                ('active', '=', True)
            ])
            
            employee_data.append({
                'id': emp.id,
                'name': emp.name,
                'workload': round(emp.current_workload, 2),
                'tasks': [{'id': t.id, 'name': t.name} for t in task_recs[:3]]
            })
            
        unassigned_recs = request.env['project.task'].sudo().search([
        ('user_ids', '=', False),
        ('active', '=', True)
        ])
        unassigned_tasks = [{'id': t.id, 'name': t.name} for t in unassigned_recs]
        return {
        'employees': employee_data,
        'unassigned_tasks': unassigned_tasks
    }

    @http.route('/api/resource/suggest', type='jsonrpc', auth='user')
    def suggest_resources(self, **kwargs):
        task_id = kwargs.get('task_id')
        if not task_id:
            return []

        task = request.env['project.task'].sudo().browse(int(task_id))
        new_task_hours = task.planned_hours
        required_skills = set(task.required_skill_ids.ids)
        
        employees = request.env['hr.employee'].sudo().search([])
        suggestions = []

        for emp in employees:
            emp_skills = set(emp.skill_ids.ids)
            
            common_skills = required_skills.intersection(emp_skills)

          
            if not common_skills:
                continue

    
            added_workload_percent = (new_task_hours / 40.0) * 100
            potential_total_load = emp.current_workload + added_workload_percent

            if potential_total_load > 100.1: 
                continue

            suggestions.append({
                'id': emp.id,
                'name': emp.name,
                'workload': round(emp.current_workload, 2),
                'match_score': len(common_skills),
                'potential_load': round(potential_total_load, 2),
                'skills': emp.skill_ids.mapped('name') if emp.skill_ids else []
            })
            
        suggestions.sort(key=lambda x: x['workload'])
        return suggestions[:5]

    @http.route('/api/resource/assign_task', type='jsonrpc', auth='user', methods=['POST'])
    def assign_task(self, **kwargs):
        task_id = kwargs.get('task_id')
        employee_id = kwargs.get('employee_id')

        task = request.env['project.task'].sudo().browse(int(task_id))
        employee = request.env['hr.employee'].sudo().browse(int(employee_id))

        if task.exists() and employee.exists():
            task.sudo().write({'user_ids':[(6,0,  [employee.user_id.id]   )]})
        
        old_employees = request.env['hr.employee'].sudo().search([('task_ids','in',[task.id])])
        old_employees.sudo().write({'task_ids':[(3,task.id)]})
        employee.sudo().write({'task_ids': [(4, task.id)]}) 
        
        return {'status': 'success', 'message': f'Task assigned to {employee.name}'}

    @http.route('/api/resource/unassign_task', type='jsonrpc', auth='user', methods=['POST'])
    def unassign_task(self, **kwargs):
        task_id = kwargs.get('task_id')
        is_delete = kwargs.get('delete', False)
        task = request.env['project.task'].sudo().browse(int(task_id))

        
        if task.exists():
            task.sudo().write({'user_ids': [(5, 0, 0)]}) 
            employees = request.env['hr.employee'].sudo().search([('task_ids', 'in', [task.id])])
            if employees:
                employees.sudo().write({'task_ids': [(3, task.id)]}) 
            
            if is_delete:
                task.sudo().write({'active': False})
                return {'status': 'success', 'message': 'Task Deleted'}
            
            return {'status': 'success', 'message': 'Task moved back to pending pool'}
        return {'status': 'error', 'message': 'Task not found'}


class ResourcePlanner(http.Controller):

    @http.route('/resource_planner', type='http', auth='user', website=False)
    def planner(self, **kw):
        return request.render("numla_resource_planner.resource_planner_template")
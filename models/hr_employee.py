from odoo import models, fields, api

class HrEmployee(models.Model):
    _inherit = "hr.employee"
    
    skill_ids = fields.Many2many(
        'hr.skill', 
        'employee_skill_rel', 
        'emp_id', 
        'skill_id', 
        string="Technical Skills"
    )

    task_ids = fields.Many2many(
        'project.task',
        relation='employee_task_rel',
        column1='emp_id',
        column2='task_id',
        string="Tasks"
    )

    current_workload = fields.Float(
        compute="_compute_workload", 
        string="Workload %", 
        store=True,
        compute_sudo=True 
    )

    @api.depends('user_id', 'task_ids', 'task_ids.planned_hours', 'task_ids.active')
    def _compute_workload(self):
        for emp in self:
            if not emp.user_id:
                emp.current_workload = 0.0
                continue
            
            active_tasks = emp.task_ids.filtered(lambda t: t.active)
            total_hours = sum(active_tasks.mapped('planned_hours'))
            
            emp.current_workload = (total_hours / 40.0) * 100
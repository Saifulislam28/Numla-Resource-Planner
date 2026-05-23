from odoo import models, fields, api

class ProjectTask(models.Model):
    _inherit = 'project.task'

    required_skill_ids = fields.Many2many('hr.skill', string="Required Skills")
    planned_hours = fields.Float(string="Planned Hours", default=0.0)

    def write(self,vals):
        res = super(ProjectTask,self).write(vals)
        if 'user_ids' in vals:
            for task in self:
                old_emps = self.env['hr.employee'].sudo().search([('task_ids','in',[task.id])])
                if old_emps:
                    old_emps.write({'task_ids':[(3,task.id)]})

                if task.user_ids:
                    new_emps = self.env['hr.employee'].sudo().search([('user_id', 'in', task.user_ids.ids)])
                    if new_emps:
        
                        new_emps.write({'task_ids': [(4, task.id)]})
        return res    
    
    def action_suggest_resources(self):
        self.ensure_one()

        domain = [('skill_ids','in',self.required_skill_ids.ids)]
        employees = self.env['hr.employee'].sudo().search(domain)
        suggested = employees.filtered(lambda e: e.current_workload < 100).sorted('current_workload')

        return {

            'name':'Ai Suggested Resources',
            'type':'ir.actions.act_window',
            'res_model':'hr.employee',
            'view_mode':'list,form',
            'views': [(False,'list'),(False,'form')],
            'domain':[('id','in',suggested.ids)],
            'target':'new'
        }
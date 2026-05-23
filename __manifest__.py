{

    'name':'Numla AI Resource Planner',
    'summary': 'AI-driven developer assignment and Gantt utilization',
    'category':'Project/Services',
    'author':'Saif Ul Islam',
    'depends': [
        'base', 
        'hr', 
        'project', 
        'hr_skills',
    ],    
    
   'data':[
        'security/ir.model.access.csv',
        'views/hr_employee_views.xml',
        'views/project_task_views.xml',
        'views/planner_templates.xml',
        'views/menu_views.xml', 
    ],


    'application':True,
    'installable':True
}
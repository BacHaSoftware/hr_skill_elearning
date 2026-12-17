from odoo.tests import TransactionCase, tagged


@tagged('post_install', '-at_install')
class TestLearningResume(TransactionCase):
    def test_enrollment_creates_employee_learning_resume(self):
        user = self.env['res.users'].create({
            'name': 'Market Learning User', 'login': 'market.learning@example.com',
        })
        employee = self.env['hr.employee'].create({
            'name': 'Market Learning Employee', 'user_id': user.id,
        })
        channel = self.env['slide.channel'].create({
            'name': 'Market Learning Course', 'channel_type': 'training',
        })
        slide = self.env['slide.slide'].create({
            'name': 'Market Learning Lesson', 'channel_id': channel.id,
            'slide_category': 'article', 'is_published': True,
        })
        membership = self.env['slide.channel.partner'].create({
            'channel_id': channel.id, 'partner_id': user.partner_id.id,
            'member_status': 'joined',
        })
        membership._recompute_completion()
        lines = self.env['hr.resume.line'].search([
            ('employee_id', '=', employee.id), ('channel_id', '=', channel.id),
        ])
        self.assertEqual(len(lines), 1)
        self.assertFalse(lines.completed)
        self.env['slide.slide.partner'].create({
            'slide_id': slide.id, 'partner_id': user.partner_id.id,
            'completed': True,
        })
        membership._recompute_completion()
        lines.invalidate_recordset()
        self.assertTrue(lines.completed)

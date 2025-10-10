from odoo import models, api, _, fields
from odoo.tools.misc import format_date


class TheoreticalSavingsYieldReportHandler(models.AbstractModel):
    _name = 'account.theoretical_savings_yield.report.handler'
    _inherit = 'account.report.custom.handler'
    _description = 'Handler to calculate theoretical savings yield report'

    def _dynamic_lines_generator(self, report, options, all_column_groups_expression_totals, warnings=None):
        """
        Generate the report lines dynamically.

        This method is called by the account_reports framework to generate
        the lines that will be displayed in the report.
        """
        lines = []

        # Generate count data from 1 to 100
        count_data = self._generate_count_data(options)

        # Create report lines for each number
        for item in count_data:
            lines.append((0, self._get_report_line(report, options, item)))

        # Add a total line at the end
        lines.append((0, self._get_total_line(report, options, count_data)))

        return lines

    def _generate_count_data(self, options):
        """
        Generate the counting data from 1 to 100.

        This is where you can add complex logic for data generation,
        database queries, calculations, etc.

        Args:
            options: Report options (date filters, comparison, etc.)

        Returns:
            List of dictionaries with number data
        """
        data = []

        # Example: You can access date filters from options
        date_from = options.get('date', {}).get('date_from')
        date_to = options.get('date', {}).get('date_to')

        for number in range(1, 101):
            # Add complex calculations here
            data.append({
                'number': number,
                'description': f'Row number {number}',
                'value': number * 10,  # Example calculation
                'is_even': number % 2 == 0,
                'is_multiple_of_10': number % 10 == 0,
                'square': number ** 2,
            })

        return data

    def _get_report_line(self, report, options, item):
        """
        Create a single report line from the data item.

        Args:
            report: The report object
            options: Report options
            item: Dictionary containing the data for this line

        Returns:
            Dictionary representing a report line
        """
        return {
            'id': report._get_generic_line_id(None, None, markup=item['number']),
            'name': f"{item['number']} - {item['description']}",
            'level': 2,
            'columns': [
                {'name': item['number']},
                {'name': 'Even' if item['is_even'] else 'Odd'},
                {'name': item['value'], 'class': 'number'},
                {'name': item['square'], 'class': 'number'},
            ],
            'unfoldable': False,
            'unfolded': False,
        }

    def _get_total_line(self, report, options, count_data):
        """
        Create a total/summary line for the report.

        Args:
            report: The report object
            options: Report options
            count_data: List of all data items

        Returns:
            Dictionary representing the total line
        """
        total_value = sum(item['value'] for item in count_data)
        total_square = sum(item['square'] for item in count_data)

        return {
            'id': report._get_generic_line_id(None, None, markup='total'),
            'name': 'Total',
            'level': 1,
            'columns': [
                {'name': ''},
                {'name': ''},
                {'name': total_value, 'class': 'number'},
                {'name': total_square, 'class': 'number'},
            ],
            'unfoldable': False,
            'unfolded': False,
            'class': 'total',
        }

    def _custom_options_initializer(self, report, options, previous_options):
        """
        Initialize custom options for the report.

        This method is called when the report is first loaded or refreshed.
        You can add custom filters, buttons, or other options here.
        """
        super()._custom_options_initializer(report, options, previous_options)

        # Example: Add a custom filter button
        options.setdefault('buttons', []).append({
            'name': _('Custom Action'),
            'action': 'custom_action',
            'sequence': 50,
        })


class CustomCountReport(models.Model):
    _name = 'account.report'
    _inherit = 'account.report'

    # This method is not needed if you define the report in XML data file
    # But shown here for reference on how to create reports programmatically

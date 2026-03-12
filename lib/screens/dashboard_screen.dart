import 'package:flutter/material.dart';
import '../api_service.dart';
import 'add_transaction_screen.dart';
import 'login_screen.dart';

class DashboardScreen extends StatefulWidget {
  @override
  _DashboardScreenState createState() => _DashboardScreenState();
}

class _DashboardScreenState extends State<DashboardScreen> {
  Map<String, dynamic>? _dashboardData;
  bool _isLoading = true;

  @override
  void initState() {
    super.initState();
    _fetchDashboard();
  }

  Future<void> _fetchDashboard() async {
    try {
      final data = await ApiService.getDashboard();
      setState(() {
        _dashboardData = data;
        _isLoading = false;
      });
    } catch (e) {
      // Handle err
      setState(() => _isLoading = false);
    }
  }

  void _logout() async {
    await ApiService.logout();
    Navigator.pushReplacement(context, MaterialPageRoute(builder: (_) => LoginScreen()));
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(
        title: Text('Dashboard'),
        actions: [
          IconButton(icon: Icon(Icons.logout), onPressed: _logout),
        ],
      ),
      body: _isLoading
          ? Center(child: CircularProgressIndicator())
          : RefreshIndicator(
              onRefresh: _fetchDashboard,
              child: ListView(
                padding: EdgeInsets.all(16),
                children: [
                  _buildSummaryCards(),
                  SizedBox(height: 24),
                  Text('Recent Expenses', style: TextStyle(fontSize: 20, fontWeight: FontWeight.bold)),
                  SizedBox(height: 8),
                  ...(_dashboardData?['recent_expenses'] as List).map((tx) => _buildTransactionCard(tx)).toList(),
                ],
              ),
            ),
      floatingActionButton: FloatingActionButton(
        onPressed: () async {
          final result = await Navigator.push(
            context,
            MaterialPageRoute(builder: (_) => AddTransactionScreen()),
          );
          if (result == true) {
            setState(() => _isLoading = true);
            _fetchDashboard();
          }
        },
        child: Icon(Icons.add),
      ),
    );
  }

  Widget _buildSummaryCards() {
    double expense = _dashboardData?['total_expenses'] ?? 0.0;
    double income = _dashboardData?['total_income'] ?? 0.0;
    double net = _dashboardData?['net_balance'] ?? 0.0;

    return Row(
      children: [
        Expanded(child: _statCard('Income', '\$${income.toStringAsFixed(2)}', Colors.green)),
        SizedBox(width: 8),
        Expanded(child: _statCard('Expense', '\$${expense.toStringAsFixed(2)}', Colors.red)),
        SizedBox(width: 8),
        Expanded(child: _statCard('Net', '\$${net.toStringAsFixed(2)}', Colors.blue)),
      ],
    );
  }

  Widget _statCard(String title, String value, Color color) {
    return Card(
      elevation: 2,
      child: Padding(
        padding: const EdgeInsets.symmetric(vertical: 16.0, horizontal: 8.0),
        child: Column(
          children: [
            Text(title, style: TextStyle(fontSize: 14, color: Colors.grey[600])),
            SizedBox(height: 8),
            Text(value, style: TextStyle(fontSize: 16, fontWeight: FontWeight.bold, color: color)),
          ],
        ),
      ),
    );
  }

  Widget _buildTransactionCard(Map<String, dynamic> tx) {
    return Card(
      margin: EdgeInsets.only(bottom: 8),
      child: ListTile(
        leading: CircleAvatar(
          backgroundColor: Colors.red[50],
          child: Icon(Icons.shopping_bag, color: Colors.red),
        ),
        title: Text(tx['title']),
        subtitle: Text('${tx['category']} • ${tx['date']}'),
        trailing: Text('\$${tx['amount']}', style: TextStyle(fontWeight: FontWeight.bold, color: Colors.red)),
      ),
    );
  }
}

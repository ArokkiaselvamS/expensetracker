import 'package:flutter/material.dart';
import 'package:image_picker/image_picker.dart';
import '../api_service.dart';

class AddTransactionScreen extends StatefulWidget {
  @override
  _AddTransactionScreenState createState() => _AddTransactionScreenState();
}

class _AddTransactionScreenState extends State<AddTransactionScreen> {
  final _titleController = TextEditingController();
  final _amountController = TextEditingController();
  final _dateController = TextEditingController(text: DateTime.now().toString().split(' ')[0]);
  
  String _type = 'expenses'; // 'expenses' or 'income'
  String _category = 'Food & Dining';
  bool _isLoading = false;
  bool _isOcrLoading = false;

  final List<String> _expenseCategories = ['Food & Dining', 'Shopping', 'Housing', 'Transportation', 'Utilities', 'Medical', 'Entertainment', 'Other'];
  final List<String> _incomeCategories = ['Salary', 'Freelance', 'Investments', 'Gifts', 'Other'];

  Future<void> _scanReceipt() async {
    final picker = ImagePicker();
    final pickedFile = await picker.pickImage(source: ImageSource.camera);
    
    if (pickedFile != null) {
      setState(() => _isOcrLoading = true);
      try {
        final data = await ApiService.extractReceipt(pickedFile.path);
        setState(() {
          if (data['title'] != null) _titleController.text = data['title'];
          if (data['amount'] != null) _amountController.text = data['amount'].toString();
          if (data['date'] != null) _dateController.text = data['date'];
        });
        ScaffoldMessenger.of(context).showSnackBar(SnackBar(content: Text('Receipt data extracted!')));
      } catch (e) {
        ScaffoldMessenger.of(context).showSnackBar(SnackBar(content: Text('Failed to extract receipt: $e')));
      } finally {
        setState(() => _isOcrLoading = false);
      }
    }
  }

  void _submit() async {
    if (_titleController.text.isEmpty || _amountController.text.isEmpty) {
      ScaffoldMessenger.of(context).showSnackBar(SnackBar(content: Text('Please fill title and amount')));
      return;
    }

    setState(() => _isLoading = true);
    try {
      await ApiService.addTransaction(
        _type,
        _titleController.text,
        double.parse(_amountController.text),
        _category,
        _dateController.text,
        '',
      );
      Navigator.pop(context, true); // Return success
    } catch (e) {
      ScaffoldMessenger.of(context).showSnackBar(SnackBar(content: Text('Failed to save transaction')));
      setState(() => _isLoading = false);
    }
  }

  @override
  Widget build(BuildContext context) {
    List<String> currentCategories = _type == 'expenses' ? _expenseCategories : _incomeCategories;
    if (!currentCategories.contains(_category)) {
      _category = currentCategories[0];
    }

    return Scaffold(
      appBar: AppBar(title: Text('Add Transaction')),
      body: SingleChildScrollView(
        padding: EdgeInsets.all(16.0),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.stretch,
          children: [
            // OCR Button
            ElevatedButton.icon(
              icon: _isOcrLoading ? SizedBox(width: 20, height: 20, child: CircularProgressIndicator(color: Colors.white, strokeWidth: 2)) : Icon(Icons.camera_alt),
              label: Text(_isOcrLoading ? 'Scanning...' : 'Scan Receipt / Auto-fill'),
              style: ElevatedButton.styleFrom(
                backgroundColor: Colors.indigo.shade100,
                foregroundColor: Colors.indigo.shade900,
                padding: EdgeInsets.symmetric(vertical: 16),
              ),
              onPressed: _isOcrLoading ? null : _scanReceipt,
            ),
            SizedBox(height: 24),
            
            // Type Selector
            ToggleButtons(
              isSelected: [_type == 'expenses', _type == 'income'],
              onPressed: (index) => setState(() => _type = index == 0 ? 'expenses' : 'income'),
              children: [Padding(padding: EdgeInsets.symmetric(horizontal: 16), child: Text('Expense')), Padding(padding: EdgeInsets.symmetric(horizontal: 16), child: Text('Income'))],
            ),
            SizedBox(height: 16),

            TextField(controller: _titleController, decoration: InputDecoration(labelText: 'Title', border: OutlineInputBorder())),
            SizedBox(height: 16),
            TextField(controller: _amountController, keyboardType: TextInputType.numberWithOptions(decimal: true), decoration: InputDecoration(labelText: 'Amount (\$)', border: OutlineInputBorder())),
            SizedBox(height: 16),
            TextField(controller: _dateController, decoration: InputDecoration(labelText: 'Date (YYYY-MM-DD)', border: OutlineInputBorder())),
            SizedBox(height: 16),
            DropdownButtonFormField<String>(
              value: _category,
              decoration: InputDecoration(labelText: 'Category', border: OutlineInputBorder()),
              items: currentCategories.map((c) => DropdownMenuItem(value: c, child: Text(c))).toList(),
              onChanged: (val) => setState(() => _category = val!),
            ),
            SizedBox(height: 32),
            ElevatedButton(
              onPressed: _isLoading ? null : _submit,
              style: ElevatedButton.styleFrom(padding: EdgeInsets.symmetric(vertical: 16)),
              child: _isLoading ? CircularProgressIndicator(color: Colors.white) : Text('Save Transaction', style: TextStyle(fontSize: 18)),
            )
          ],
        ),
      ),
    );
  }
}

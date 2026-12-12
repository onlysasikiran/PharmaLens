Attribute VB_Name = "ReportFormatting"
Option Explicit

Public Sub FormatReport()
    Dim cross As Worksheet, card As Worksheet, gaps As Range, rule As FormatCondition
    Dim lastRow As Long
    Set cross = ThisWorkbook.Worksheets("Crosstabs")
    Set card = ThisWorkbook.Worksheets("Company X Scorecard")

    With cross
        .Range("A5:G5,A13:F13").Font.Bold = True
        .Range("B5").Value = "Peer companies"
        .Range("C5").Value = "Valid adoption n"
        .Range("E5").Value = "Valid training n"
        .Range("D13").Value = "Valid peers"
        .Range("B6:C9,E6:E9").NumberFormat = "0"
        .Range("D6:D9,F6:F9").NumberFormat = "0.0""%"""
        .Range("G6:G9").NumberFormat = "0.0"
        lastRow = .Cells(.Rows.Count, "A").End(xlUp).Row
        If lastRow >= 14 Then
            .Range("D14:E" & lastRow).NumberFormat = "0"
            .Range("F14:F" & lastRow).NumberFormat = "0.0%"
        End If
    End With

    Set gaps = card.Range("J6:J13")
    gaps.NumberFormat = "+0.0;-0.0;0.0"
    gaps.FormatConditions.Delete
    Set rule = gaps.FormatConditions.Add(xlExpression, Formula1:="=AND(ISNUMBER(J6),J6<0)")
    rule.Interior.Color = RGB(255, 231, 220)
    Set rule = gaps.FormatConditions.Add(xlExpression, Formula1:="=AND(ISNUMBER(J6),J6>0)")
    rule.Interior.Color = RGB(220, 241, 232)
End Sub

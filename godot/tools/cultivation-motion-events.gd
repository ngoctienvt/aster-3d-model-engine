extends Node

signal marked(event: StringName)

func step(): marked.emit(&"step")
func contact(): marked.emit(&"contact")
func release(): marked.emit(&"release")


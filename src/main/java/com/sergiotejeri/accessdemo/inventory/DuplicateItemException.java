package com.sergiotejeri.accessdemo.inventory;

public class DuplicateItemException extends RuntimeException {
    public DuplicateItemException() {
        super("The inventory item already exists");
    }
}

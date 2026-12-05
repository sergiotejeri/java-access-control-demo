package com.sergiotejeri.accessdemo.inventory;

import java.util.List;

import jakarta.validation.Valid;
import org.springframework.http.HttpStatus;
import org.springframework.web.bind.annotation.ExceptionHandler;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.ResponseStatus;
import org.springframework.web.bind.annotation.RestController;
import org.springframework.http.ProblemDetail;

@RestController
public class InventoryController {
    private final InventoryService inventoryService;

    public InventoryController(InventoryService inventoryService) {
        this.inventoryService = inventoryService;
    }

    @GetMapping("/api/inventory")
    public List<InventoryItem> list() {
        return inventoryService.list();
    }

    @PostMapping("/api/inventory")
    @ResponseStatus(HttpStatus.CREATED)
    public InventoryItem add(@Valid @RequestBody CreateInventoryItem request) {
        return inventoryService.add(request);
    }

    @GetMapping("/api/admin/summary")
    public InventorySummary summary() {
        return inventoryService.summary();
    }

    @ExceptionHandler(DuplicateItemException.class)
    public ProblemDetail duplicateItem() {
        return ProblemDetail.forStatusAndDetail(HttpStatus.CONFLICT, "The inventory item already exists");
    }
}

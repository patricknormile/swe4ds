include: "new_model.view"
view: deprecate_me {
  extends: [new_model]

  derived_table: {
    sql:
      select *
      from prod_silver.new_model as deprecate_me__deprecated ;;
  }
}

<script lang="ts">
import type { PropType } from 'vue'
import type { SelectOption } from '@/types/Common'
import { computed, defineComponent, ref, watch } from 'vue'
import { useI18n } from 'vue-i18n'
import InputRequiredSymbol from '@/components/atoms/InputRequiredSymbol.vue'

export default defineComponent({
  components: {
    InputRequiredSymbol,
  },

  props: {
    labelText: {
      type: String,
      required: false,
      default: '',
    },
    options: {
      type: Array as PropType<string[]>,
      required: false,
    },
    optionObjs: {
      type: Array as PropType<SelectOption[]>,
      required: false,
    },
    defaultOptionText: {
      type: String,
      required: false,
    },
    errorText: {
      type: String,
      required: false,
      default: '',
    },
    helperText: {
      type: String,
      default: '',
    },
    helperTexts: {
      type: Array,
      default: () => [],
    },
    optionsLabelTransKey: {
      type: String,
      required: false,
    },
    isWidthFull: {
      type: Boolean,
      required: false,
      default: true,
    },
    isRequired: {
      type: Boolean,
      required: false,
      default: false,
    },
    hasError: {
      type: Boolean,
      required: false,
      default: false,
    },
    modelValue: {
      type: String,
      required: false,
      default: '',
    },
  },

  setup(props, context) {
    const { t } = useI18n()

    const selectedValue = ref(props.modelValue)

    watch(
      () => props.modelValue,
      (value) => {
        selectedValue.value = value
      }
    )

    watch(selectedValue, (value, oldValue) => {
      context.emit('update:modelValue', value)
      context.emit('change', value, oldValue)
    })

    const optionText = (key: string) => {
      if (!props.optionsLabelTransKey) return key
      return t(`${props.optionsLabelTransKey}.${key}`)
    }

    const isApplyErrorStyle = computed(() => {
      return props.errorText.length > 0 || props.hasError
    })

    return {
      selectedValue,
      optionText,
      isApplyErrorStyle,
    }
  },
})
</script>

<template>
  <div>
    <label
      v-if="labelText"
      class="block mb-2 text-sm font-medium text-gray-900 dark:text-white"
      :class="{ 'text-danger-700 dark:text-danger-500': isApplyErrorStyle }"
    >
      <span>{{ labelText }}</span>
      <InputRequiredSymbol v-if="isRequired" />
    </label>

    <select
      v-model="selectedValue"
      class="bg-gray-50 cursor-pointer pr-10 border text-gray-900 text-sm rounded-base focus:ring-blue-500 focus:border-blue-500 block p-2.5 dark:bg-gray-700 dark:border-gray-600 dark:placeholder-gray-400 dark:text-white dark:focus:ring-blue-500 dark:focus:border-blue-500"
      :class="{
        'w-full': isWidthFull,
        'border-gray-300': !isApplyErrorStyle,
        'bg-danger-50 border-danger-500 text-danger-900 placeholder-danger-700 focus:ring-danger-500 focus:border-danger-500 dark:text-danger-500 dark:placeholder-danger-500 dark:border-danger-500':
          isApplyErrorStyle,
      }"
    >
      <option
        v-if="defaultOptionText"
        value=""
      >
        {{ defaultOptionText }}
      </option>
      <option
        v-if="optionObjs"
        v-for="(optionObj, index) in optionObjs"
        :key="`${index}-${optionObj.value}`"
        :value="optionObj.value"
        :selected="optionObj.value === selectedValue"
        :disabled="optionObj.disabled"
        v-text="optionObj.label"
      ></option>
      <option
        v-else
        v-for="(optionValue, index) in options"
        :key="`${index}-${optionValue}`"
        :value="optionValue"
        :selected="optionValue === selectedValue"
        v-text="optionText(optionValue)"
      ></option>
    </select>
    <p
      v-if="errorText"
      class="mt-2 text-sm text-danger-600 dark:text-danger-500"
    >
      {{ errorText }}
    </p>
    <p
      v-if="helperText"
      class="mt-2 text-xs text-gray-500 dark:text-gray-400"
    >
      {{ helperText }}
    </p>
    <div
      v-if="helperTexts.length > 0"
      class="mt-2 text-xs text-gray-500 dark:text-gray-400"
    >
      <div
        v-for="(helperText, index) in helperTexts"
        :key="index"
        :class="{ 'mt-2': index > 0 }"
      >
        {{ helperText }}
      </div>
    </div>
  </div>
</template>
